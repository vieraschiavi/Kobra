// © 2026 Martín Viera. Todos los derechos reservados.

// ¿Este pago es de MV Kobra AI? Lo preguntan los dos lugares que emiten una
// licencia (`verify-payment.js` y `webhook-mercadopago.js`).
//
// Por la misma cuenta de MercadoPago se cobran otros productos, y varios
// tienen un plan que también se llama "pro" o "starter". Mirar solo
// `metadata.plan` hacía que un pago de otro producto —más barato— saliera por
// el webhook con una licencia de Kobra: alcanzaba con mandarle su número.
const { COMPRABLES, PRODUCTO, TASA_UYU } = require("./checkout");

function esDeKobra(data) {
  const md = data.metadata || {};
  if (md.producto) return md.producto === PRODUCTO;
  // Los pagos anteriores a `metadata.producto` no dicen de qué son: se les
  // pide que el monto cubra al menos la mitad del precio del plan. La mitad y
  // no el precio exacto, porque el tipo de cambio de la compra pudo ser otro.
  const comprado = COMPRABLES[md.plan];
  const monto = Number(data.transaction_amount);
  const tasa = { USD: 1, UYU: TASA_UYU }[data.currency_id];
  if (!comprado || !tasa || !(monto > 0)) return true;   // lo resuelve quien emite
  return monto >= (comprado.price * tasa) / 2;
}

module.exports = { esDeKobra };
