// © 2026 Martín Viera. Todos los derechos reservados.

// Atribución de `landing/marketing.js` cuando la visita NO trae UTM.
//
// Hasta acá, el que llegaba desde Google o desde un post de LinkedIn sin UTM
// quedaba como "directo": el canal orgánico, que es justo el que la estrategia
// quiere medir, no aparecía en ningún pedido de demo. Ahora el referrer dice
// de dónde vino (google/organic, linkedin/social, otro-sitio/referral).
//
// Lo que NO cambia: una campaña con UTM sigue mandando 30 días. El que entra
// por un post con UTM y vuelve desde el buscador sigue contando para el post.
//
// Vive en api/ porque `npm test` corre api/*.test.js; .vercelignore lo deja
// fuera del deploy.
const { test } = require("node:test");
const assert = require("node:assert/strict");
const { origenDelReferrer, resolverUtm, DIAS_UTM } = require("../landing/marketing.js");

const HOST = "mvkobranzaia.com";
const AHORA = Date.UTC(2026, 11, 23, 12, 0, 0);
const DIA = 864e5;

function visita(o) {
  return resolverUtm(Object.assign({ deUrl: {}, referrer: "", hostPropio: HOST,
                                     guardado: null, ahora: AHORA }, o));
}

// ── De qué sitio viene ──────────────────────────────────────────────────────
test("un buscador es tráfico orgánico, con el nombre del buscador", () => {
  assert.deepEqual(origenDelReferrer("https://www.google.com/", HOST), { source: "google", medium: "organic" });
  assert.deepEqual(origenDelReferrer("https://www.google.com.uy/", HOST), { source: "google", medium: "organic" });
  assert.deepEqual(origenDelReferrer("https://www.bing.com/search?q=cobranzas", HOST), { source: "bing", medium: "organic" });
  assert.deepEqual(origenDelReferrer("https://duckduckgo.com/", HOST), { source: "duckduckgo", medium: "organic" });
});

test("LinkedIn, por web, por su acortador o por la app de Android, es social", () => {
  for (const r of ["https://www.linkedin.com/", "https://lnkd.in/abc", "android-app://com.linkedin.android/"]) {
    assert.deepEqual(origenDelReferrer(r, HOST), { source: "linkedin", medium: "social" }, r);
  }
});

test("Gmail en la web o en la app es email", () => {
  for (const r of ["https://mail.google.com/", "android-app://com.google.android.gm/"]) {
    assert.deepEqual(origenDelReferrer(r, HOST), { source: "gmail", medium: "email" }, r);
  }
});

test("cualquier otro sitio es referral, con su dominio sin www", () => {
  assert.deepEqual(origenDelReferrer("https://www.camaradecomercio.com.uy/socios", HOST),
                   { source: "camaradecomercio.com.uy", medium: "referral" });
});

test("un dominio que solo se parece a Google no se hace pasar por orgánico", () => {
  assert.deepEqual(origenDelReferrer("https://google.com.trampa.example/", HOST),
                   { source: "google.com.trampa.example", medium: "referral" });
});

test("navegar dentro del propio sitio no es un origen", () => {
  for (const r of ["https://mvkobranzaia.com/pt/", "https://www.mvkobranzaia.com/",
                   "https://app.mvkobranzaia.com/x"]) {
    assert.deepEqual(origenDelReferrer(r, HOST), {}, r);
  }
  // Un preview de Vercel navegándose a sí mismo tampoco.
  assert.deepEqual(origenDelReferrer("https://kobra-abc-mv13.vercel.app/", "kobra-abc-mv13.vercel.app"), {});
});

test("un referrer vacío, roto o con otro esquema no inventa un origen", () => {
  for (const r of ["", null, undefined, "no-es-una-url", "javascript:alert(1)", "file:///etc/passwd"]) {
    assert.deepEqual(origenDelReferrer(r, HOST), {}, String(r));
  }
});

// ── Qué origen gana ─────────────────────────────────────────────────────────
test("sin UTM y llegando desde Google, la visita queda como google/organic", () => {
  const r = visita({ referrer: "https://www.google.com/" });
  assert.deepEqual(r.utm, { source: "google", medium: "organic" });
  assert.deepEqual(r.guardar, { utm: { source: "google", medium: "organic" }, ts: AHORA, auto: true });
});

test("la UTM de la URL le gana al referrer", () => {
  const deUrl = { source: "linkedin", medium: "dm", campaign: "fundadores-2027q1" };
  const r = visita({ deUrl, referrer: "https://www.google.com/" });
  assert.deepEqual(r.utm, deUrl);
  assert.deepEqual(r.guardar, { utm: deUrl, ts: AHORA });
});

test("una campaña con UTM guardada no la pisa una vuelta desde el buscador", () => {
  const campana = { source: "linkedin", medium: "organic", campaign: "fundadores-2027q1", content: "li-post-03" };
  const r = visita({ referrer: "https://www.google.com/", guardado: { utm: campana, ts: AHORA - 2 * DIA } });
  assert.deepEqual(r.utm, campana);
  assert.equal(r.guardar, null, "no hay nada nuevo que guardar");
});

test("un origen deducido del referrer sí lo reemplaza un referrer más nuevo", () => {
  const r = visita({ referrer: "https://www.linkedin.com/",
                     guardado: { utm: { source: "google", medium: "organic" }, ts: AHORA - DIA, auto: true } });
  assert.deepEqual(r.utm, { source: "linkedin", medium: "social" });
  assert.equal(r.guardar.auto, true);
});

test("el que vuelve tecleando la dirección conserva el origen de su primera visita", () => {
  const google = { source: "google", medium: "organic" };
  const r = visita({ guardado: { utm: google, ts: AHORA - 5 * DIA, auto: true } });
  assert.deepEqual(r.utm, google);
  assert.equal(r.guardar, null);
});

test(`pasados ${DIAS_UTM} días lo guardado ya no cuenta`, () => {
  const viejo = { utm: { source: "linkedin", medium: "dm" }, ts: AHORA - (DIAS_UTM + 1) * DIA };
  assert.deepEqual(visita({ guardado: viejo }).utm, {});
  assert.deepEqual(visita({ guardado: viejo, referrer: "https://www.bing.com/" }).utm,
                   { source: "bing", medium: "organic" });
});

test("lo guardado roto o con fecha futura se ignora", () => {
  for (const guardado of [{}, { utm: "x" }, { utm: { source: "a" }, ts: "ayer" },
                          { utm: { source: "a" }, ts: AHORA + DIA }]) {
    assert.deepEqual(visita({ guardado }).utm, {}, JSON.stringify(guardado));
  }
});

test("el source deducido respeta el alfabeto y el largo que acepta el servidor", () => {
  const largo = "https://" + "a".repeat(120) + ".example/";
  const { source } = origenDelReferrer(largo, HOST);
  assert.ok(source.length <= 80, `source de ${source.length} caracteres`);
  assert.match(source, /^[A-Za-z0-9._\-+]+$/);
});
