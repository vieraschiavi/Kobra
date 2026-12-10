// © 2026 Martín Viera. Todos los derechos reservados.

// Buzón de contacto: la consulta tiene que llegar, con quién la mandó y de qué
// campaña vino, sin abrir una puerta a inyección de cabeceras ni a spam.
const { test } = require("node:test");
const assert = require("node:assert");

function res() {
  return {
    statusCode: null, body: null, cabeceras: {},
    setHeader(k, v) { this.cabeceras[k] = v; },
    status(c) { this.statusCode = c; return this; },
    json(b) { this.body = b; return this; },
  };
}
const req = (body, extra = {}) => ({
  method: "POST", body, headers: {}, socket: { remoteAddress: "5.6.7.8" }, ...extra,
});

const COMPLETO = { nombre: "Ana Pérez", email: "ana@empresa.com", tel: "099 000 000",
                   asunto: "Precio Pro", pregunta: "¿Se integra con Avaya?" };

function cargar({ clave = "re_prueba" } = {}) {
  if (clave) process.env.RESEND_API_KEY = clave;
  else delete process.env.RESEND_API_KEY;
  for (const m of ["./contacto", "./solicitar-demo", "./_ratelimit", "./_origen"]) {
    delete require.cache[require.resolve(m)];
  }
  return require("./contacto");
}

/** Doble de `fetch` que registra los mails que salieron hacia Resend. */
function red({ falla = false, lanza = false } = {}) {
  const reg = { mails: [] };
  const anterior = global.fetch;
  global.fetch = async (url, opts) => {
    if (lanza) throw new Error("sin red");
    if (String(url).includes("api.resend.com")) reg.mails.push(JSON.parse(opts.body));
    return falla ? { ok: false, status: 500, text: async () => "boom" }
                 : { ok: true, json: async () => ({}) };
  };
  reg.restaurar = () => { global.fetch = anterior; };
  return reg;
}

async function enviar(h, body, opciones) {
  const n = red(opciones);
  const r = res();
  try { await h(req(body), r); } finally { n.restaurar(); }
  return { r, mails: n.mails };
}

test("solo acepta POST", async () => {
  const h = cargar();
  const r = res();
  await h(req(COMPLETO, { method: "GET" }), r);
  assert.equal(r.statusCode, 405);
});

test("una consulta completa sale por mail con reply_to del visitante y su origen", async () => {
  const h = cargar();
  const origen = { utm_source: "linkedin", utm_medium: "dm",
                   utm_campaign: "fundadores-2027q1", utm_content: "li-dm1", pagina: "/" };
  const { r, mails } = await enviar(h, { ...COMPLETO, origen });
  assert.equal(r.statusCode, 200);
  assert.equal(mails.length, 1);
  const m = mails[0];
  assert.equal(m.reply_to, "ana@empresa.com");
  assert.match(m.subject, /^Consulta · Precio Pro · Ana Pérez$/);
  assert.match(m.text, /Origen: {3}linkedin \/ dm \/ fundadores-2027q1 \/ li-dm1 · entró por: \//);
  assert.match(m.text, /¿Se integra con Avaya\?/);
});

test("sin nombre, mail o consulta no se manda nada", async () => {
  for (const falta of ["nombre", "email", "pregunta"]) {
    const h = cargar();
    const { r, mails } = await enviar(h, { ...COMPLETO, [falta]: "  " });
    assert.equal(r.statusCode, 400, `pasó sin ${falta}`);
    assert.deepEqual(r.body.campos, [falta]);
    assert.equal(mails.length, 0);
  }
});

test("teléfono y asunto son opcionales", async () => {
  const h = cargar();
  const { r, mails } = await enviar(h, { ...COMPLETO, tel: "", asunto: "" });
  assert.equal(r.statusCode, 200);
  assert.match(mails[0].subject, /sin asunto/);
});

test("un mail inválido se rechaza", async () => {
  const h = cargar();
  const { r } = await enviar(h, { ...COMPLETO, email: "no-es-mail" });
  assert.equal(r.statusCode, 400);
  assert.equal(r.body.error, "email_invalido");
});

test("un bot que completa el campo trampa recibe 200 y no sale ningún mail", async () => {
  const h = cargar();
  const { r, mails } = await enviar(h, { ...COMPLETO, web: "http://spam.example" });
  assert.equal(r.statusCode, 200);
  assert.equal(mails.length, 0);
});

test("los saltos de línea no llegan al asunto, pero sí se conservan en la consulta", async () => {
  const h = cargar();
  const { mails } = await enviar(h, { ...COMPLETO, asunto: "Hola\r\nBcc: x@spam.com",
                                      pregunta: "línea 1\r\nlínea 2\u0000" });
  assert.ok(!/[\r\n]/.test(mails[0].subject));
  assert.match(mails[0].text, /línea 1\nlínea 2\n/);
  assert.ok(!mails[0].text.includes("\u0000"));
});

test("los campos se recortan a su tope", () => {
  const { leerFormulario, MAX } = cargar();
  const d = leerFormulario({ nombre: "n".repeat(500), pregunta: "p".repeat(9000) });
  assert.equal(d.nombre.length, MAX.nombre);
  assert.equal(d.pregunta.length, MAX.pregunta);
});

test("un cuerpo vacío o no-objeto no rompe el handler", async () => {
  for (const body of [undefined, null, "texto", 42]) {
    const h = cargar();
    const { r } = await enviar(h, body);
    assert.equal(r.statusCode, 400, String(body));
  }
});

test("sin RESEND_API_KEY responde 503 con el mail de contacto para el fallback", async () => {
  const h = cargar({ clave: "" });
  const { r, mails } = await enviar(h, COMPLETO);
  assert.equal(r.statusCode, 503);
  assert.equal(r.body.error, "sin_configurar");
  assert.equal(r.body.contacto, require("./solicitar-demo").DESTINO);
  assert.equal(mails.length, 0);
});

test("si Resend rechaza o la red falla responde 502", async () => {
  for (const opciones of [{ falla: true }, { lanza: true }]) {
    const h = cargar();
    const { r } = await enviar(h, COMPLETO, opciones);
    assert.equal(r.statusCode, 502, JSON.stringify(opciones));
    assert.equal(r.body.error, "no_se_pudo_enviar");
  }
});

test("pasado el freno por IP responde 429 y deja de mandar", async () => {
  const h = cargar();
  const estados = [];
  for (let i = 0; i < 7; i++) estados.push((await enviar(h, COMPLETO)).r.statusCode);
  assert.deepEqual(estados.slice(0, 5), [200, 200, 200, 200, 200]);
  assert.ok(estados.slice(5).every((s) => s === 429), JSON.stringify(estados));
});
