// © 2026 Martín Viera. Todos los derechos reservados.

// El origen de cada lead viene del navegador: dato ajeno. Lo que se fija acá es
// que nunca entre al mail ni al registro algo distinto de las claves conocidas,
// recortadas y en una sola línea.
const { test } = require("node:test");
const assert = require("node:assert");
const o = require("./_origen");

test("normalizar se queda solo con las claves conocidas y no vacías", () => {
  const r = o.normalizar({ utm_source: " linkedin ", utm_medium: "dm",
                           utm_campaign: "", otro: "x", __proto__x: "y" });
  assert.deepEqual(r, { utm_source: "linkedin", utm_medium: "dm" });
});

test("normalizar devuelve null ante lo que no es un objeto o queda vacío", () => {
  for (const malo of [null, undefined, "linkedin", 42, ["utm_source"], {}, { otro: "x" }]) {
    assert.equal(o.normalizar(malo), null, JSON.stringify(malo));
  }
});

test("normalizar saca saltos de línea y caracteres de control", () => {
  const r = o.normalizar({ utm_campaign: "fundadores\r\nBcc: spam@x.com\u0000" });
  assert.ok(!/[\r\n\u0000]/.test(r.utm_campaign), r.utm_campaign);
  assert.match(r.utm_campaign, /^fundadores Bcc: spam@x.com$/);
});

test("normalizar recorta valores largos al máximo", () => {
  const r = o.normalizar({ utm_content: "a".repeat(5000) });
  assert.equal(r.utm_content.length, o.MAX);
});

test("normalizar ignora valores que no son texto", () => {
  assert.equal(o.normalizar({ utm_source: { $gt: "" }, utm_medium: 7 }), null);
});

test("resumen arma una línea legible con huecos marcados", () => {
  assert.equal(o.resumen(null), "directo o sin datos");
  assert.equal(
    o.resumen({ utm_source: "linkedin", utm_medium: "dm", ref: "linkedin.com", pagina: "/en/" }),
    "linkedin / dm / - / - · ref: linkedin.com · entró por: /en/");
});

test("compacto no deja barras de más y respeta el tope de bytes", () => {
  assert.equal(o.compacto(null), "");
  assert.equal(o.compacto({ utm_source: "email", utm_content: "mail2" }), "email/mail2");
  const largo = o.compacto({ utm_source: "x".repeat(100), utm_medium: "y".repeat(100) });
  assert.equal(largo.length, o.MAX_COMPACTO);
});
