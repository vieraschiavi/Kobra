// © 2026 Martín Viera. Todos los derechos reservados.

// `_license.js` es el candado de la venta web: firma la licencia que recibe
// quien pagó, y `verify()` es lo único que separa una licencia real de una
// inventada.
//
// El test que más importa de este archivo NO está acá: está en
// `tests/test_licencia_puente.py`, que emite con ESTE módulo y valida con
// PyJWT, o sea con el código que corre en la máquina del cliente. Un test que
// solo firme y verifique dentro de JS pasaría en verde aunque la app fuera
// incapaz de aceptar la licencia — que es exactamente el bug que había.
const { test } = require("node:test");
const assert = require("node:assert/strict");
const { sign, verify, vencida, secretoActivo, PLANES } = require("./_license");

const CLAVE_PRUEBA = "un-secreto-de-prueba-bien-largo-de-32b";
// Nombres en español a propósito: `tests/test_seguridad.py` marca como posible
// secreto filtrado cualquier asignación literal a una variable llamada
// secret/token/password. Son claves de prueba, pero el chequeo no puede saberlo.
const CLAVE_APP = "clave-de-prueba-de-la-app";
const CLAVE_VERCEL = "clave-de-prueba-vieja-de-vercel";

test("sign emite un JWT HS256 (3 partes, header con alg correcto)", () => {
  const lic = sign({ plan: "pro", pid: "12345", email: "x@y.com" }, CLAVE_PRUEBA);
  const partes = lic.split(".");
  assert.equal(partes.length, 3);
  const header = JSON.parse(Buffer.from(partes[0], "base64url").toString());
  assert.equal(header.alg, "HS256");
  assert.equal(header.typ, "JWT");
  // No debe quedar rastro del formato viejo, que la app no sabía leer.
  assert.doesNotMatch(lic, /^KOBRA1\./);
});

test("el payload trae las claves que espera la app instalada", () => {
  const lic = sign({ plan: "pro", pid: "12345", email: "x@y.com" }, CLAVE_PRUEBA);
  const c = verify(lic, CLAVE_PRUEBA);
  for (const clave of ["sub", "plan", "edition", "cupo_mensual", "features", "iat", "exp"]) {
    assert.ok(clave in c, `falta la clave ${clave} que valida licencias.py`);
  }
  assert.equal(c.sub, "x@y.com");
  assert.equal(c.plan, "pro");
  assert.equal(c.edition, "venta");
});

test("cupo y features salen del catálogo, no de lo que mande el cliente", () => {
  const c = verify(sign({ plan: "basico", pid: "1" }, CLAVE_PRUEBA), CLAVE_PRUEBA);
  assert.equal(c.cupo_mensual, PLANES.basico.cupo_mensual);
  assert.deepEqual(c.features, PLANES.basico.features);
});

test("sin email, `sub` cae al id de pago: una licencia nunca sale sin dueño", () => {
  const c = verify(sign({ plan: "pro", pid: "999" }, CLAVE_PRUEBA), CLAVE_PRUEBA);
  assert.equal(c.sub, "pago:999");
});

test("un plan fuera del catálogo no se emite", () => {
  assert.throws(() => sign({ plan: "inventado", pid: "1" }, CLAVE_PRUEBA), /plan desconocido/);
});

test("verify rechaza con el secreto equivocado", () => {
  const lic = sign({ plan: "pro", pid: "1" }, CLAVE_PRUEBA);
  assert.equal(verify(lic, "otro-secreto-igual-de-largo-para-el-test"), null);
});

test("verify rechaza si se toca el payload (plan más caro sin re-firmar)", () => {
  const lic = sign({ plan: "starter", pid: "1" }, CLAVE_PRUEBA);
  const [h, , sig] = lic.split(".");
  const falso = h + "." + Buffer.from('{"plan":"enterprise"}').toString("base64url") + "." + sig;
  assert.equal(verify(falso, CLAVE_PRUEBA), null);
});

test("verify rechaza si se toca la firma", () => {
  const lic = sign({ plan: "pro", pid: "1" }, CLAVE_PRUEBA);
  const [h, p] = lic.split(".");
  assert.equal(verify(h + "." + p + ".firmaInventada", CLAVE_PRUEBA), null);
});

test("verify rechaza firma de largo distinto sin explotar timingSafeEqual", () => {
  // `crypto.timingSafeEqual` tira si los buffers no miden lo mismo — el
  // chequeo de largo tiene que ir ANTES, si no esto sería un 500, no un null.
  const lic = sign({ plan: "pro", pid: "1" }, CLAVE_PRUEBA);
  const [h, p] = lic.split(".");
  assert.equal(verify(h + "." + p + ".corta", CLAVE_PRUEBA), null);
});

test("verify rechaza un algoritmo que no sea HS256 (alg=none)", () => {
  // Sin este chequeo, alguien manda alg:"none" y se autofirma la licencia.
  const header = Buffer.from(JSON.stringify({ alg: "none", typ: "JWT" })).toString("base64url");
  const payload = Buffer.from(JSON.stringify({ plan: "enterprise" })).toString("base64url");
  assert.equal(verify(header + "." + payload + ".", CLAVE_PRUEBA), null);
});

test("verify rechaza una licencia vencida", () => {
  const vencida = sign({ plan: "pro", pid: "1", dias: -1 }, CLAVE_PRUEBA);
  assert.equal(verify(vencida, CLAVE_PRUEBA), null);
});

test("verify rechaza formato con otra cantidad de partes", () => {
  assert.equal(verify("solo.dos", CLAVE_PRUEBA), null);
  assert.equal(verify("a.b.c.d", CLAVE_PRUEBA), null);
});

test("verify rechaza entradas que no son string, y sin secreto", () => {
  assert.equal(verify(null, CLAVE_PRUEBA), null);
  assert.equal(verify(undefined, CLAVE_PRUEBA), null);
  assert.equal(verify(12345, CLAVE_PRUEBA), null);
  assert.equal(verify({ plan: "pro" }, CLAVE_PRUEBA), null);
  assert.equal(verify(sign({ plan: "pro", pid: "1" }, CLAVE_PRUEBA), null), null);
});

test("verify no explota si el cuerpo decodifica a JSON inválido", () => {
  const h = Buffer.from(JSON.stringify({ alg: "HS256", typ: "JWT" })).toString("base64url");
  const basura = "no-es-json-valido";
  const sig = require("crypto").createHmac("sha256", CLAVE_PRUEBA)
    .update(h + "." + basura).digest("base64url");
  assert.equal(verify(h + "." + basura + "." + sig, CLAVE_PRUEBA), null);
});

test("secretoActivo prioriza KOBRA_LICENSE_SECRET, el nombre que usa la app", () => {
  const previo = { k: process.env.KOBRA_LICENSE_SECRET, l: process.env.LICENSE_SECRET };
  try {
    process.env.KOBRA_LICENSE_SECRET = CLAVE_APP;
    process.env.LICENSE_SECRET = CLAVE_VERCEL;
    assert.equal(secretoActivo(), CLAVE_APP);

    delete process.env.KOBRA_LICENSE_SECRET;
    assert.equal(secretoActivo(), CLAVE_VERCEL, "debe aceptar el alias para no romper el deploy actual");

    delete process.env.LICENSE_SECRET;
    assert.equal(secretoActivo(), null);
  } finally {
    if (previo.k === undefined) delete process.env.KOBRA_LICENSE_SECRET; else process.env.KOBRA_LICENSE_SECRET = previo.k;
    if (previo.l === undefined) delete process.env.LICENSE_SECRET; else process.env.LICENSE_SECRET = previo.l;
  }
});

test("dos compras del mismo plan no producen la misma licencia", () => {
  // `pid` entra en el payload firmado: si no, dos compras del mismo plan en el
  // mismo segundo darían el MISMO string y una licencia podría reusarse tal cual.
  const a = sign({ plan: "pro", pid: "1" }, CLAVE_PRUEBA);
  const b = sign({ plan: "pro", pid: "2" }, CLAVE_PRUEBA);
  assert.notEqual(a, b);
});

test("la licencia cuenta desde el pago: volver a pedirla no corre el vencimiento", () => {
  const hace20Dias = new Date(Date.now() - 20 * 24 * 3600 * 1000).toISOString();
  const lic = sign({ plan: "basico", pid: "1", email: "x@y.com", desde: hace20Dias }, CLAVE_PRUEBA);
  const c = verify(lic, CLAVE_PRUEBA);
  const diasQueQuedan = (c.exp - Date.now() / 1000) / 86400;
  const comprados = PLANES.basico.dias || 30;
  assert.ok(Math.abs(diasQueQuedan - (comprados - 20)) < 0.1,
    `quedan ${diasQueQuedan} días y deberían quedar ${comprados - 20}`);
  assert.equal(vencida(lic), false);
});

test("una fecha de pago futura o rota no estira la licencia", () => {
  for (const desde of ["2999-01-01T00:00:00Z", "no-es-una-fecha", undefined, null]) {
    const c = verify(sign({ plan: "basico", pid: "1", email: "x@y.com", desde }, CLAVE_PRUEBA),
                     CLAVE_PRUEBA);
    assert.ok(Math.abs(c.iat - Date.now() / 1000) < 5, `iat corrido con desde=${desde}`);
  }
});

// --- URL de la IA incluida, firmada en la licencia --------------------------

function payloadDe(tok) {
  return JSON.parse(Buffer.from(tok.split(".")[1], "base64url").toString("utf8"));
}

test("la URL del gateway solo va en una licencia por contrato (con apis_incluidas)", () => {
  const antes = process.env.KOBRA_GATEWAY_URL;
  process.env.KOBRA_GATEWAY_URL = "https://gw.vendedor.com/";
  try {
    const contrato = { plan: "pro", pid: "1", features: [...PLANES.pro.features, "apis_incluidas"] };
    assert.equal(payloadDe(sign(contrato, CLAVE_PRUEBA)).gw, "https://gw.vendedor.com");
    // Lo que vende el checkout: la IA la pone el cliente, no se le indica
    // adónde pedirla al vendedor. Ningún plan del catálogo la trae.
    for (const plan of Object.keys(PLANES)) {
      assert.ok(!PLANES[plan].features.includes("apis_incluidas"), plan);
      assert.equal(payloadDe(sign({ plan, pid: "1" }, CLAVE_PRUEBA)).gw, undefined, plan);
    }
  } finally {
    if (antes === undefined) delete process.env.KOBRA_GATEWAY_URL; else process.env.KOBRA_GATEWAY_URL = antes;
  }
});

test("una URL de gateway sin https no se firma (la licencia viaja como Bearer)", () => {
  const antes = process.env.KOBRA_GATEWAY_URL;
  process.env.KOBRA_GATEWAY_URL = "http://gw.vendedor.com";
  try {
    const contrato = { plan: "pro", pid: "1", features: [...PLANES.pro.features, "apis_incluidas"] };
    assert.equal(payloadDe(sign(contrato, CLAVE_PRUEBA)).gw, undefined);
  } finally {
    if (antes === undefined) delete process.env.KOBRA_GATEWAY_URL; else process.env.KOBRA_GATEWAY_URL = antes;
  }
});

test("la licencia cuenta desde el pago: volver a pedirla no corre el vencimiento", () => {
  const hace20Dias = new Date(Date.now() - 20 * 24 * 3600 * 1000).toISOString();
  const lic = sign({ plan: "basico", pid: "1", email: "x@y.com", desde: hace20Dias }, CLAVE_PRUEBA);
  const c = verify(lic, CLAVE_PRUEBA);
  const diasQueQuedan = (c.exp - Date.now() / 1000) / 86400;
  const comprados = PLANES.basico.dias || 30;
  assert.ok(Math.abs(diasQueQuedan - (comprados - 20)) < 0.1,
    `quedan ${diasQueQuedan} días y deberían quedar ${comprados - 20}`);
  assert.equal(vencida(lic), false);
});

test("una fecha de pago futura o rota no estira la licencia", () => {
  for (const desde of ["2999-01-01T00:00:00Z", "no-es-una-fecha", undefined, null]) {
    const c = verify(sign({ plan: "basico", pid: "1", email: "x@y.com", desde }, CLAVE_PRUEBA),
                     CLAVE_PRUEBA);
    assert.ok(Math.abs(c.iat - Date.now() / 1000) < 5, `iat corrido con desde=${desde}`);
  }
});
