// © 2026 Martín Viera. Todos los derechos reservados.

// Servicios que se cobran por MercadoPago pero NO son una licencia.
//
// El caso que lo hizo necesario: la tarjeta de Starter dice "licencia +
// US$49/mes de soporte" y el checkout cobraba solo los US$690. Ahora la
// primera compra de Starter cobra licencia + el 1.er mes de soporte, y cada mes
// siguiente se paga `soporte_starter` (30 días, pago único: MercadoPago con
// esta integración no hace débito automático).
//
// Por qué un catálogo aparte y no una fila más de PLANES/MODULOS_VENTA: los
// dos lados que reciben el pago (`webhook-mercadopago.js` y
// `verify-payment.js`) firman una licencia con lo que diga `metadata.plan`.
// Un pago de soporte no habilita nada nuevo en el programa —el Starter ya
// tiene su licencia de 365 días—, así que firmar algo sería regalar producto o
// pisar la licencia que ya tiene. Estos se registran y se avisa al dueño, nada
// más. Espejo de backend_venta/licencias.py::SERVICIOS_VENTA.

const SERVICIOS = {
  soporte_starter: { title: "MV Kobra AI · Soporte Starter (30 días)", price: 49.0, dias: 30 },
};

/** ¿`plan` es un servicio (se cobra, no se licencia)? Sin heredar de
 *  Object.prototype: "constructor" o "__proto__" no son servicios. */
function esServicio(plan) {
  return typeof plan === "string" && Object.prototype.hasOwnProperty.call(SERVICIOS, plan);
}

module.exports = { SERVICIOS, esServicio };
