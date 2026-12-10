// © 2026 Martín Viera. Todos los derechos reservados.

// Atribución de leads de primera mano: de qué campaña vino cada visitante.
//
// Guarda en `localStorage` los `utm_*` con los que entró (o el sitio que lo
// mandó) y los expone en `window.kobraOrigen()`, que los formularios de demo y
// de contacto adjuntan al pedido. Así cada lead llega con su fuente y el
// embudo LinkedIn / email / WhatsApp / orgánico se puede medir por canal.
//
// Por qué así y no con GA4 o un pixel:
//   * la CSP del sitio no admite scripts de otros dominios (lo fija
//     tests/test_seguridad.py) y este archivo es local;
//   * no hay cookies ni identificador del visitante: solo parámetros de la
//     campaña y el dominio de origen, que no son datos personales. Por eso no
//     hace falta banner de consentimiento.
//
// Modelo: "último toque no directo". Una visita con `utm_*` pisa lo guardado;
// una que llega desde otro sitio (Google, LinkedIn) también; una visita directa
// o una navegación interna conserva lo que había, mientras siga vigente.
(function (raiz) {
  "use strict";

  var CLAVE = "kobra_origen";
  var VIGENCIA_MS = 90 * 24 * 3600 * 1000;
  var PARAMS = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"];
  var MAX = 100;
  var BUSCADORES = /(^|\.)(google|bing|duckduckgo|yahoo|ecosia|yandex)\./;

  function limpiar(v) {
    if (typeof v !== "string") return "";
    // eslint-disable-next-line no-control-regex
    return v.replace(/[\u0000-\u001f\u007f]+/g, " ").trim().slice(0, MAX);
  }

  function hostDe(url) {
    try { return new URL(url).hostname.toLowerCase(); } catch (e) { return ""; }
  }

  /** Dominio del referrer si es OTRO sitio; "" si es el propio o no hay. */
  function referrerExterno(referrer, hostPropio) {
    var h = hostDe(referrer);
    var propio = String(hostPropio || "").toLowerCase().replace(/^www\./, "");
    if (!h || !propio) return h;
    var hs = h.replace(/^www\./, "");
    if (hs === propio || hs.slice(-(propio.length + 1)) === "." + propio) return "";
    return h;
  }

  /**
   * Decide qué origen queda guardado. Pura: no lee el navegador.
   *
   * @param {{search: string, referrer: string, host: string, pagina: string,
   *          ahora: number, previo: object|null}} v
   * @returns {object|null} el origen a guardar, o null si no hay nada que guardar
   */
  function resolver(v) {
    var q = null;
    try { q = new URLSearchParams(v.search || ""); } catch (e) { q = null; }
    var ext = referrerExterno(v.referrer, v.host);
    var pagina = limpiar(v.pagina || "");

    var utm = {};
    var hayUtm = false;
    PARAMS.forEach(function (p) {
      var val = q ? limpiar(q.get(p) || "") : "";
      if (val) { utm[p] = val; hayUtm = true; }
    });
    if (hayUtm) {
      if (ext) utm.ref = ext;
      if (pagina) utm.pagina = pagina;
      utm.ts = v.ahora;
      return utm;
    }
    if (ext) {
      var r = { utm_source: ext, utm_medium: BUSCADORES.test(ext) ? "organic" : "referral",
                ref: ext, ts: v.ahora };
      if (pagina) r.pagina = pagina;
      return r;
    }
    var previo = v.previo;
    var vigente = previo && typeof previo === "object" && typeof previo.ts === "number" &&
                  v.ahora - previo.ts >= 0 && v.ahora - previo.ts < VIGENCIA_MS;
    return vigente ? previo : null;
  }

  /** Copia del origen sin la marca de tiempo interna: lo que viaja al servidor. */
  function paraEnviar(origen) {
    if (!origen || typeof origen !== "object") return null;
    var r = {};
    Object.keys(origen).forEach(function (k) { if (k !== "ts") r[k] = origen[k]; });
    return Object.keys(r).length ? r : null;
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { resolver: resolver, paraEnviar: paraEnviar,
                       referrerExterno: referrerExterno, limpiar: limpiar,
                       VIGENCIA_MS: VIGENCIA_MS, CLAVE: CLAVE };
    return;
  }

  function leer() {
    try { return JSON.parse(raiz.localStorage.getItem(CLAVE) || "null"); } catch (e) { return null; }
  }

  var previo = leer();
  var nuevo = resolver({ search: raiz.location.search, referrer: raiz.document.referrer,
                         host: raiz.location.hostname, pagina: raiz.location.pathname,
                         ahora: Date.now(), previo: previo });
  if (nuevo && nuevo !== previo) {
    try { raiz.localStorage.setItem(CLAVE, JSON.stringify(nuevo)); } catch (e) { /* modo privado: se usa en memoria */ }
  }
  raiz.kobraOrigen = function () { return paraEnviar(leer() || nuevo); };
})(typeof window !== "undefined" ? window : this);
