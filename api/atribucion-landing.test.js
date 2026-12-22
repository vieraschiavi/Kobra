// © 2026 Martín Viera. Todos los derechos reservados.

// Tests de `landing/atribucion.js` (el script del navegador que firma cada lead
// con su campaña). Vive en api/ porque es donde `npm test` busca los tests de
// Node, que es el gate que corre en CI.
const { test } = require("node:test");
const assert = require("node:assert");
const a = require("../landing/atribucion.js");

const AHORA = Date.UTC(2027, 0, 15);
const base = (extra) => ({ search: "", referrer: "", host: "mvkobranzaia.com",
                           pagina: "/", ahora: AHORA, previo: null, ...extra });

test("una visita con utm_* guarda la campaña completa", () => {
  const r = a.resolver(base({
    search: "?utm_source=linkedin&utm_medium=dm&utm_campaign=fundadores-2027q1&utm_content=li-dm1",
    referrer: "https://www.linkedin.com/feed/", pagina: "/en/" }));
  assert.deepEqual(r, { utm_source: "linkedin", utm_medium: "dm",
                        utm_campaign: "fundadores-2027q1", utm_content: "li-dm1",
                        ref: "www.linkedin.com", pagina: "/en/", ts: AHORA });
});

test("utm_* pisa un origen anterior todavía vigente", () => {
  const previo = { utm_source: "google", utm_medium: "organic", ts: AHORA - 1000 };
  const r = a.resolver(base({ search: "?utm_source=email&utm_medium=outbound", previo }));
  assert.equal(r.utm_source, "email");
  assert.equal(r.utm_medium, "outbound");
});

test("un buscador sin utm se registra como orgánico; otro sitio como referral", () => {
  assert.equal(a.resolver(base({ referrer: "https://www.google.com.uy/" })).utm_medium, "organic");
  const li = a.resolver(base({ referrer: "https://lnkd.in/abc" }));
  assert.deepEqual([li.utm_source, li.utm_medium], ["lnkd.in", "referral"]);
});

test("la navegación interna y la visita directa conservan el origen vigente", () => {
  const previo = { utm_source: "linkedin", utm_medium: "dm", ts: AHORA - 86400000 };
  for (const referrer of ["https://mvkobranzaia.com/pedir-demo",
                          "https://www.mvkobranzaia.com/", ""]) {
    assert.strictEqual(a.resolver(base({ referrer, previo })), previo, referrer);
  }
});

test("un origen vencido o con fecha inválida no se conserva", () => {
  const vencido = { utm_source: "linkedin", ts: AHORA - a.VIGENCIA_MS - 1 };
  const futuro = { utm_source: "linkedin", ts: AHORA + 1000 };
  const roto = { utm_source: "linkedin", ts: "ayer" };
  for (const previo of [vencido, futuro, roto, "basura", null]) {
    assert.equal(a.resolver(base({ previo })), null, JSON.stringify(previo));
  }
});

test("los valores se recortan y pierden saltos de línea", () => {
  const r = a.resolver(base({ search: "?utm_campaign=" + encodeURIComponent("x\r\ny" + "z".repeat(500)) }));
  assert.ok(!/[\r\n]/.test(r.utm_campaign));
  assert.equal(r.utm_campaign.length, 100);
});

test("un search malformado no rompe y se trata como visita sin campaña", () => {
  assert.equal(a.resolver(base({ search: "%%%" })), null);
});

test("paraEnviar quita la marca de tiempo y devuelve null si no queda nada", () => {
  assert.deepEqual(a.paraEnviar({ utm_source: "x", ts: 1 }), { utm_source: "x" });
  assert.equal(a.paraEnviar({ ts: 1 }), null);
  assert.equal(a.paraEnviar(null), null);
});
