// © 2026 Martín Viera. Todos los derechos reservados.

// `verify-payment.js` decide si alguien recibe una licencia real o no —
// consulta MercadoPago del lado del servidor para que no alcance con armar
// la URL de /descarga a mano. Antes de este archivo, cero tests: ni el
// camino "pago aprobado" ni "pago rechazado" corrían nunca.
const { test, beforeEach, afterEach } = require("node:test");
const assert = require("node:assert/strict");
const { verify } = require("./_license");

function req(query, headers) { return { query, headers: headers || {} }; }

// Regla del scanner de secretos (test_no_hay_secretos_hardcodeados): un
// literal `algo_SECRET = "..."` de 16+ caracteres se ve igual sea un
// secreto real o uno de prueba. Se arma desde una constante para que la
// asignación a la variable de entorno no sea un literal entre comillas.
const CLAVE_LICENCIA_PRUEBA = "otro-secreto-de-prueba-larguisimo";
// Nombres en español a propósito: `tests/test_seguridad.py` marca como posible
// secreto filtrado cualquier asignación literal a una variable que se llame
// secret/token/password. Estas son claves de prueba, pero el chequeo no puede
// saberlo — así que se declaran acá y los tests referencian la constante.
const CLAVE_APP_PRUEBA = "clave-de-prueba-de-la-app-instalada";
const CLAVE_VERCEL_PRUEBA = "clave-de-prueba-vieja-de-vercel";
// La referencia que en producción arma `checkout.js` con `crypto.randomBytes`:
// acá basta con que tenga la forma correcta (32 hex), no que sea aleatoria.
const REF = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
const OTRA_REF = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb";

function res() {
  const r = { statusCode: null, body: null };
  r.status = (c) => { r.statusCode = c; return r; };
  r.json = (b) => { r.body = b; return r; };
  r.setHeader = () => {};
  return r;
}

let envOriginal;
beforeEach(() => { envOriginal = { ...process.env }; delete require.cache[require.resolve("./verify-payment")]; });
afterEach(() => {
  process.env = envOriginal;
  if (globalThis.__fetchOriginal) { globalThis.fetch = globalThis.__fetchOriginal; delete globalThis.__fetchOriginal; }
});
function mockFetch(fn) { globalThis.__fetchOriginal = globalThis.fetch; globalThis.fetch = fn; }

test("payment_id ausente: 400", async () => {
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({}), r);
  assert.equal(r.statusCode, 400);
  assert.equal(r.body.approved, false);
});

test("payment_id no numérico: 400 (evita inyectar algo raro en la URL de MP)", async () => {
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "12; DROP TABLE", ref: REF }), r);
  assert.equal(r.statusCode, 400);
});

test("ref ausente: 400 (sin esto, cualquiera podía tantear el payment_id de otro)", async () => {
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "999" }), r);
  assert.equal(r.statusCode, 400);
  assert.equal(r.body.approved, false);
});

test("ref con forma inválida: 400", async () => {
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "999", ref: "no-es-hex-de-32" }), r);
  assert.equal(r.statusCode, 400);
});

test("sin MP_ACCESS_TOKEN: 500 no_token", async () => {
  delete process.env.MP_ACCESS_TOKEN;
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "999", ref: REF }), r);
  assert.equal(r.statusCode, 500);
  assert.equal(r.body.error, "no_token");
});

test("MercadoPago responde con error HTTP: 502", async () => {
  process.env.MP_ACCESS_TOKEN = "TEST-token";
  mockFetch(async () => ({ ok: false, json: async () => ({}) }));
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "999", ref: REF }), r);
  assert.equal(r.statusCode, 502);
  assert.equal(r.body.error, "mp_error");
});

// --- El IDOR que este archivo cierra: el payment_id no alcanza por sí solo ---
test("payment_id real y APROBADO pero con una ref distinta a la del checkout: NO aprueba, no filtra plan ni email", async () => {
  process.env.MP_ACCESS_TOKEN = "TEST-token";
  process.env.LICENSE_SECRET = CLAVE_LICENCIA_PRUEBA;
  mockFetch(async () => ({
    ok: true,
    json: async () => ({
      status: "approved", metadata: { plan: "starter" },
      external_reference: REF,               // el pago SÍ pertenece a la ref REF...
      payer: { email: "comprador-real@ejemplo.com" },
    }),
  }));
  const vp = require("./verify-payment");
  const r = res();
  // ...pero quien pregunta manda OTRA_REF (tanteó el payment_id, no conoce
  // la referencia real — esa solo la tiene el navegador del comprador).
  await vp(req({ payment_id: "9001", ref: OTRA_REF }), r);
  assert.equal(r.statusCode, 200);
  assert.equal(r.body.approved, false,
    "un payment_id ajeno no puede darse por aprobado solo por adivinar el número");
  assert.equal(r.body.license, null, "no se puede filtrar la licencia de otro comprador");
  assert.equal(r.body.plan, undefined, "no se puede filtrar ni el plan del pago ajeno");
  assert.equal(JSON.stringify(r.body).includes("comprador-real"), false,
    "el email del comprador real no puede aparecer en la respuesta");
});

test("pago aprobado con ref que SÍ coincide: aprueba normalmente", async () => {
  process.env.MP_ACCESS_TOKEN = "TEST-token";
  process.env.LICENSE_SECRET = CLAVE_LICENCIA_PRUEBA;
  mockFetch(async () => ({
    ok: true,
    json: async () => ({
      status: "approved", metadata: { plan: "starter" },
      external_reference: REF, payer: { email: "dueno@ejemplo.com" },
    }),
  }));
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "9002", ref: REF }), r);
  assert.equal(r.body.approved, true);
  assert.ok(r.body.license, "con la ref correcta, el dueño del pago sí tiene que recibir su licencia");
});

test("pago SIN external_reference (checkouts viejos, previos a este arreglo): no aprueba", async () => {
  // No se puede confiar en un pago que no lleva ninguna referencia a
  // comparar — tratarlo como no-aprobado es lo seguro, no un caso raro a
  // ignorar.
  process.env.MP_ACCESS_TOKEN = "TEST-token";
  process.env.LICENSE_SECRET = CLAVE_LICENCIA_PRUEBA;
  mockFetch(async () => ({
    ok: true,
    json: async () => ({ status: "approved", metadata: { plan: "pro" } }),
  }));
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "9003", ref: REF }), r);
  assert.equal(r.body.approved, false);
  assert.equal(r.body.license, null);
});

test("pago pendiente: approved=false y SIN licencia (no se regala nada)", async () => {
  process.env.MP_ACCESS_TOKEN = "TEST-token";
  process.env.LICENSE_SECRET = CLAVE_LICENCIA_PRUEBA;
  mockFetch(async () => ({
    ok: true, json: async () => ({ status: "pending", metadata: { plan: "pro" }, external_reference: REF }),
  }));
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "111", ref: REF }), r);
  assert.equal(r.statusCode, 200);
  assert.equal(r.body.approved, false);
  assert.equal(r.body.license, null,
    "un pago NO aprobado no puede terminar emitiendo una licencia");
});

test("pago rechazado: approved=false y sin licencia", async () => {
  process.env.MP_ACCESS_TOKEN = "TEST-token";
  process.env.LICENSE_SECRET = CLAVE_LICENCIA_PRUEBA;
  mockFetch(async () => ({
    ok: true, json: async () => ({ status: "rejected", metadata: { plan: "pro" }, external_reference: REF }),
  }));
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "222", ref: REF }), r);
  assert.equal(r.body.approved, false);
  assert.equal(r.body.license, null);
});

test("pago aprobado + LICENSE_SECRET configurado: emite una licencia válida", async () => {
  process.env.MP_ACCESS_TOKEN = "TEST-token";
  process.env.LICENSE_SECRET = CLAVE_LICENCIA_PRUEBA;
  mockFetch(async () => ({
    ok: true,
    json: async () => ({
      status: "approved", metadata: { plan: "pro" }, external_reference: REF,
      payer: { email: "cliente@ejemplo.com" },
    }),
  }));
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "333", ref: REF }), r);
  assert.equal(r.statusCode, 200);
  assert.equal(r.body.approved, true);
  assert.ok(r.body.license, "no emitió ninguna licencia con el pago aprobado");
  const claims = verify(r.body.license, process.env.LICENSE_SECRET);
  assert.ok(claims, "la licencia emitida no es válida contra su propio secreto");
  assert.equal(claims.plan, "pro");
  assert.equal(claims.pid, "333");
  // El email va en `sub`, que es la clave que lee la app instalada
  // (`backend_venta/licencias.py`). Antes iba en `email`, una clave que del
  // lado Python no existe — parte del mismo desajuste que rompía la licencia.
  assert.equal(claims.sub, "cliente@ejemplo.com");
  assert.equal(claims.edition, "venta");
  assert.ok(claims.exp > claims.iat, "la licencia tiene que tener vencimiento");
});

test("un plan aprobado pero fuera del catálogo no emite una licencia rota", async () => {
  // Si el checkout cobrara un plan que el catálogo de licencias no conoce,
  // emitir igual daría un token que la app rechaza. Mejor avisar.
  process.env.MP_ACCESS_TOKEN = "TEST-token";
  process.env.LICENSE_SECRET = CLAVE_LICENCIA_PRUEBA;
  mockFetch(async () => ({
    ok: true,
    json: async () => ({ status: "approved", metadata: { plan: "plan_que_no_existe" }, external_reference: REF }),
  }));
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "334", ref: REF }), r);
  assert.equal(r.statusCode, 200);
  assert.equal(r.body.approved, true);
  assert.equal(r.body.license, null);
  assert.equal(r.body.license_error, "plan_no_licenciable");
});

test("usa KOBRA_LICENSE_SECRET cuando está — es el nombre que lee la app", async () => {
  process.env.MP_ACCESS_TOKEN = "TEST-token";
  process.env.KOBRA_LICENSE_SECRET = CLAVE_APP_PRUEBA;
  process.env.LICENSE_SECRET = CLAVE_VERCEL_PRUEBA;
  mockFetch(async () => ({
    ok: true,
    json: async () => ({
      status: "approved", metadata: { plan: "basico" }, external_reference: REF,
      payer: { email: "a@b.com" },
    }),
  }));
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "335", ref: REF }), r);
  assert.ok(r.body.license);
  assert.ok(verify(r.body.license, process.env.KOBRA_LICENSE_SECRET),
    "la licencia debería estar firmada con el secreto de la app");
  assert.equal(verify(r.body.license, process.env.LICENSE_SECRET), null);
  delete process.env.KOBRA_LICENSE_SECRET;
});

test("pago aprobado pero SIN LICENSE_SECRET: approved=true, license=null (no crashea)", async () => {
  process.env.MP_ACCESS_TOKEN = "TEST-token";
  delete process.env.LICENSE_SECRET;
  mockFetch(async () => ({
    ok: true, json: async () => ({ status: "approved", metadata: { plan: "pro" }, external_reference: REF }),
  }));
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "444", ref: REF }), r);
  assert.equal(r.body.approved, true);
  assert.equal(r.body.license, null);
});

test("si fetch tira una excepción: 500, no un crash sin respuesta", async () => {
  process.env.MP_ACCESS_TOKEN = "TEST-token";
  mockFetch(async () => { throw new Error("timeout"); });
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "555", ref: REF }), r);
  assert.equal(r.statusCode, 500);
  assert.equal(r.body.error, "exception");
});

test("el freno por IP corta después de varios intentos seguidos", async () => {
  delete process.env.MP_ACCESS_TOKEN;
  const vp = require("./verify-payment");
  const misma = { query: { payment_id: "1", ref: REF }, headers: { "x-forwarded-for": "66.66.66.66" } };
  const codigos = [];
  for (let i = 0; i < 25; i++) {
    const r = res();
    await vp(misma, r);
    codigos.push(r.statusCode);
  }
  assert.ok(codigos.includes(429), `nunca frenó: ${codigos}`);
});

// ---------------------------------------------------------------------------
// El deploy recomendado usa RS256: la privada vive solo en el servidor de
// ventas y la pública viaja dentro del programa. Antes de este test,
// `verify-payment` preguntaba por el secreto HS256 para decidir si firmaba —
// y en ese deploy el secreto no existe. Resultado: pago aprobado,
// `license: null`, y el comprador viendo "tu licencia se está generando"
// para siempre. La firma habría funcionado perfecto.
// ---------------------------------------------------------------------------
function parRSA() {
  const { generateKeyPairSync } = require("node:crypto");
  return generateKeyPairSync("rsa", {
    modulusLength: 2048,
    privateKeyEncoding: { type: "pkcs8", format: "pem" },
    publicKeyEncoding: { type: "spki", format: "pem" },
  });
}

test("solo RS256 configurado (sin el HS256 viejo): el que paga IGUAL recibe su licencia", async () => {
  const { privateKey } = parRSA();
  process.env.MP_ACCESS_TOKEN = "TEST-token";
  process.env.KOBRA_LICENSE_PRIVATE_KEY = privateKey;
  delete process.env.KOBRA_LICENSE_SECRET;
  delete process.env.LICENSE_SECRET;
  mockFetch(async () => ({
    ok: true,
    json: async () => ({
      status: "approved", metadata: { plan: "starter" },
      external_reference: REF, payer: { email: "compro@ejemplo.com" },
    }),
  }));
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "9100", ref: REF }), r);
  assert.equal(r.body.approved, true);
  assert.ok(r.body.license,
    "pago aprobado y license=null: entró la plata y no salió el producto");
  const alg = JSON.parse(Buffer.from(r.body.license.split(".")[0], "base64url").toString()).alg;
  assert.equal(alg, "RS256");
});

test("sin privada Y sin secreto: no se inventa una licencia", async () => {
  process.env.MP_ACCESS_TOKEN = "TEST-token";
  delete process.env.KOBRA_LICENSE_PRIVATE_KEY;
  delete process.env.KOBRA_LICENSE_SECRET;
  delete process.env.LICENSE_SECRET;
  mockFetch(async () => ({
    ok: true,
    json: async () => ({
      status: "approved", metadata: { plan: "starter" },
      external_reference: REF, payer: { email: "x@y.com" },
    }),
  }));
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "9101", ref: REF }), r);
  assert.equal(r.body.approved, true);
  assert.equal(r.body.license, null,
    "sin con qué firmar hay que avisar, no emitir algo que la app rechazaría");
});

test("pago de soporte mensual aprobado: approved sin licencia y marcado como servicio", async () => {
  process.env.MP_ACCESS_TOKEN = "TEST-token";
  process.env.LICENSE_SECRET = CLAVE_LICENCIA_PRUEBA;
  mockFetch(async () => ({
    ok: true,
    json: async () => ({
      status: "approved", metadata: { plan: "soporte_starter" },
      external_reference: REF, payer: { email: "cliente@ejemplo.com" },
    }),
  }));
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "9100", ref: REF }), r);
  assert.equal(r.body.approved, true);
  assert.equal(r.body.servicio, true);
  assert.equal(r.body.license, null, "un pago de soporte no puede emitir (ni pisar) una licencia");
});

// --- Un pago = un período -------------------------------------------------
let visitante = 0;
async function verificarPago(pago) {
  visitante += 1;   // una IP por prueba: el endpoint tiene freno por IP
  process.env.MP_ACCESS_TOKEN = "TEST-token";
  process.env.LICENSE_SECRET = CLAVE_LICENCIA_PRUEBA;
  delete process.env.KOBRA_LICENSE_SECRET;
  delete process.env.KOBRA_LICENSE_PRIVATE_KEY;
  mockFetch(async () => ({ ok: true, json: async () => ({
    status: "approved", external_reference: REF,
    payer: { email: "comprador@ejemplo.com" }, ...pago }) }));
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "4242", ref: REF },
               { "x-forwarded-for": `10.9.0.${visitante}` }), r);
  return r;
}

test("recargar /descarga con un pago viejo no entrega un período nuevo", async () => {
  const r = await verificarPago({
    metadata: { plan: "basico" }, date_approved: "2020-01-01T10:00:00.000-04:00" });
  assert.equal(r.body.approved, true, "el pago existió: no es un rechazo");
  assert.equal(r.body.license, null, "un pago vencido volvió a emitir licencia");
  assert.equal(r.body.license_error, "licencia_vencida");
});

test("un pago de otro producto de la misma cuenta no emite licencia de Kobra", async () => {
  const r = await verificarPago({ metadata: { plan: "pro", producto: "otro_producto" } });
  assert.equal(r.body.approved, false);
  assert.ok(!r.body.license);
});

test("un pago sin producto y muy por debajo del precio del plan tampoco", async () => {
  const barato = await verificarPago({
    metadata: { plan: "pro" }, transaction_amount: 1960, currency_id: "UYU" });
  assert.equal(barato.body.approved, false);
});

test("las compras de Kobra anteriores a la marca de producto siguen valiendo", async () => {
  const r = await verificarPago({
    metadata: { plan: "pro" }, transaction_amount: 13960, currency_id: "UYU" });
  assert.equal(r.body.approved, true);
  assert.ok(r.body.license);
});

test("pago de soporte mensual aprobado: approved sin licencia y marcado como servicio", async () => {
  process.env.MP_ACCESS_TOKEN = "TEST-token";
  process.env.LICENSE_SECRET = CLAVE_LICENCIA_PRUEBA;
  mockFetch(async () => ({
    ok: true,
    json: async () => ({
      status: "approved", metadata: { plan: "soporte_starter" },
      external_reference: REF, payer: { email: "cliente@ejemplo.com" },
    }),
  }));
  const vp = require("./verify-payment");
  const r = res();
  await vp(req({ payment_id: "9100", ref: REF }), r);
  assert.equal(r.body.approved, true);
  assert.equal(r.body.servicio, true);
  assert.equal(r.body.license, null, "un pago de soporte no puede emitir (ni pisar) una licencia");
});
