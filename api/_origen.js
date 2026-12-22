// © 2026 Martín Viera. Todos los derechos reservados.

// De dónde vino cada lead: lo que manda `landing/atribucion.js` desde el
// navegador, limpio antes de llegar al mail o al registro de pedidos.
//
// Por qué existe: la estrategia de captación reparte el esfuerzo entre LinkedIn,
// email frío, WhatsApp y orgánico, y sin esto no había forma de saber cuál
// trajo cada pedido de demo. Vercel Web Analytics cuenta visitas pero no sabe
// quién se convirtió; acá cada lead llega firmado con su `utm_*`.
//
// Lo que llega del navegador es dato del visitante, no nuestro: se aceptan solo
// las claves conocidas, se recortan y se les sacan los saltos de línea (van a
// parar al cuerpo de un mail y a un JSON). Nada de acá levanta una excepción:
// un origen roto no puede costar un lead.

const CLAVES = ["utm_source", "utm_medium", "utm_campaign", "utm_content",
                "utm_term", "ref", "pagina"];
const MAX = 100;
// Lo que se guarda en Edge Config va en una sola cadena corta: el almacén se
// poda por bytes (ver `_pedidos.js`) y cada carácter de más es un pedido menos.
const MAX_COMPACTO = 80;

function limpio(v) {
  if (typeof v !== "string") return "";
  // eslint-disable-next-line no-control-regex
  return v.replace(/[\u0000-\u001f\u007f]+/g, " ").trim().slice(0, MAX);
}

/** Objeto con solo las claves conocidas y no vacías, o null si no queda nada. */
function normalizar(origen) {
  if (!origen || typeof origen !== "object" || Array.isArray(origen)) return null;
  const r = {};
  for (const k of CLAVES) {
    const v = limpio(origen[k]);
    if (v) r[k] = v;
  }
  return Object.keys(r).length ? r : null;
}

/** Una línea legible para el mail: `fuente / medio / campaña / pieza · ref · página`. */
function resumen(origen) {
  if (!origen) return "directo o sin datos";
  const base = [origen.utm_source, origen.utm_medium, origen.utm_campaign,
                origen.utm_content].map((v) => v || "-").join(" / ");
  const extra = [];
  if (origen.ref) extra.push("ref: " + origen.ref);
  if (origen.pagina) extra.push("entró por: " + origen.pagina);
  return extra.length ? `${base} · ${extra.join(" · ")}` : base;
}

/** `fuente/medio/campaña/pieza` sin huecos, para el registro de pedidos. */
function compacto(origen) {
  if (!origen) return "";
  return [origen.utm_source, origen.utm_medium, origen.utm_campaign,
          origen.utm_content].filter(Boolean).join("/").slice(0, MAX_COMPACTO);
}

module.exports = { normalizar, resumen, compacto, CLAVES, MAX, MAX_COMPACTO };
