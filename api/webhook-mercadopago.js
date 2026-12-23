// © 2026 Martín Viera. Todos los derechos reservados.

// Webhook de MercadoPago: la red de seguridad del cobro.
//
// EL PROBLEMA QUE RESUELVE
// Hasta acá, la licencia se emitía en UN solo lugar: `verify-payment.js`,
// disparado por el navegador del comprador al volver del pago
// (`landing/descarga.html`). Si el comprador cerraba la pestaña, se quedaba
// sin señal, o el fetch fallaba, la plata entraba y NO quedaba ningún rastro
// del lado del servidor de que había una licencia por entregar. El único
// mecanismo de recuperación era que el cliente escribiera por mail.
//
// MercadoPago avisa server-to-server cada vez que un pago cambia de estado.
// Ese aviso llega igual aunque el comprador haya cerrado todo — es el único
// camino que no depende de su navegador.
//
// LA REGLA, Y POR QUÉ
// Esta URL es PÚBLICA: cualquiera puede hacerle POST. Así que el cuerpo del
// aviso NO se cree para nada — no se lee de ahí ni el estado, ni el monto, ni
// el plan. Lo único que se toma es un id ("mirá este pago") y con eso se
// vuelve a consultar la API de MercadoPago con el access token del vendedor,
// que es la única fuente de verdad. Un atacante que invente un aviso solo
// logra que releamos un pago real; no puede fabricar uno aprobado.
//
// Es el mismo criterio que ya usa `verify-payment.js` (que además exige la
// referencia del checkout para no revelarle a un tercero los datos de un pago
// ajeno). Acá esa comprobación NO hace falta y sería contraproducente: el
// aviso no viene del navegador de nadie, no le devuelve datos a quien llama
// (siempre responde 200 vacío) y su función es justamente cubrir el caso en
// que el comprador perdió su referencia.
//
// QUÉ HACE CON EL PAGO APROBADO
// Emite la licencia (idéntica a la de `verify-payment.js`: mismo `sign`,
// mismo secreto, mismo `pid`) y se la manda por mail al comprador, con copia
// al dueño. Si no hay `RESEND_API_KEY` configurada, igual deja el registro en
// los logs de la función para poder recuperarla a mano — nunca se pierde en
// silencio, que es exactamente lo que pasaba antes.
//
// CONFIGURACIÓN: ninguna del lado de MercadoPago — `checkout.js` manda
// `notification_url` apuntando acá en cada preferencia que crea, así que sabe
// adónde avisar sin tocar nada en su panel. Del lado del mail hay dos
// variables opcionales, y el webhook funciona sin ninguna de las dos:
//   · RESEND_API_KEY — sin ella no se manda ningún mail (la licencia igual se
//     emite y queda en el log de la función).
//   · RESEND_FROM    — remitente. Sin ella se usa el compartido de prueba de
//     Resend, que entrega solo a la casilla del titular de la cuenta: el mail
//     al comprador va a rebotar hasta que haya un dominio propio verificado.

const { sign, vencida, secretoActivo, puedeFirmar } = require("./_license");
const { esDeKobra } = require("./_pago");
const { limitar, permitir } = require("./_ratelimit");
// `enviarUno` y `remitente` vivían acá. Se mudaron a _aviso.js cuando el
// checkout empezó a mandar mail también: tener dos copias de `remitente()`
// significa que el día que se verifique el dominio propio en Resend, la que se
// olvide de actualizar sigue mandando desde la casilla de prueba.
const { AVISOS_AL_DUENO, enviarUno } = require("./_aviso");
const { SERVICIOS, esServicio } = require("./_servicios");

/** Pago aprobado de un servicio (soporte mensual): no hay licencia que
 *  emitir. Se avisa al dueño —que es quien presta el soporte y tiene que
 *  saber hasta cuándo está cubierto ese cliente— y se le manda el
 *  comprobante al comprador. */
async function avisarServicio(email, plan, paymentId, aprobado) {
  const s = SERVICIOS[plan];
  // Desde la fecha de APROBACIÓN, no desde "ahora": MercadoPago reintenta el
  // aviso (y manda webhook + IPN del mismo pago), y cada reintento tiene que
  // decir la misma fecha. Los mails pueden llegar repetidos —este endpoint no
  // guarda estado—, pero nunca con fechas distintas.
  const desde = Date.parse(aprobado || "");
  const base = Number.isFinite(desde) ? desde : Date.now();
  const hasta = new Date(base + s.dias * 86400000).toISOString().slice(0, 10);
  const clave = process.env.RESEND_API_KEY;
  if (!clave) {
    console.error("webhook-mp: pago de servicio aprobado sin mail configurado —",
                  "payment_id:", paymentId, "servicio:", plan, "email:", email,
                  "cubierto hasta:", hasta);
    return { comprador: false, dueno: false, hasta: hasta };
  }
  if (!permitirMail(paymentId)) return { comprador: false, dueno: false, hasta: hasta };
  const asunto = "MV Kobra AI · " + s.title.replace(/^MV Kobra AI · /, "") + " — pago recibido";
  const cuerpo =
    "Recibimos tu pago de " + s.title + ".\n\n" +
    "Cubre " + s.dias + " días: hasta el " + hasta + ".\n" +
    "No hace falta activar nada en el programa: tu licencia sigue siendo la misma.\n\n" +
    "Nº de operación: " + paymentId + "\n" +
    "Cualquier duda, respondé este mail.";
  const dueno = await enviarUno(clave, AVISOS_AL_DUENO, asunto,
    cuerpo + "\n\nComprador: " + (email || "desconocido"));
  const comprador = email ? await enviarUno(clave, email, asunto, cuerpo) : false;
  return { comprador: comprador, dueno: dueno, hasta: hasta };
}

/** El id del pago que viene en el aviso, en cualquiera de las formas en que
 *  MercadoPago lo manda (IPN viejo con `topic`/`id`, o Webhooks con
 *  `type`/`data.id`, por query o por body). Solo es un puntero: lo que diga
 *  el resto del aviso no se usa. */
function idDePago(req) {
  const q = req.query || {};
  const b = (req.body && typeof req.body === "object") ? req.body : {};
  const tipo = String(q.type || q.topic || b.type || b.topic || "").toLowerCase();
  // Los avisos de `merchant_order` traen el id de la ORDEN, no del pago:
  // consultarlo contra /v1/payments daría 404. Se ignoran — el pago que
  // interesa dispara además su propio aviso de tipo `payment`.
  if (tipo && tipo !== "payment") return null;
  const id = q["data.id"] || q.id || (b.data && b.data.id) || b.id;
  const limpio = String(id == null ? "" : id).trim();
  return /^[0-9]+$/.test(limpio) ? limpio : null;
}

async function enviarLicencia(email, plan, paymentId, license) {
  const clave = process.env.RESEND_API_KEY;
  if (!clave) return { comprador: false, dueno: false };
  const cuerpo =
    "¡Gracias por tu compra!\n\n" +
    "Tu licencia de MV Kobra AI (plan " + plan + "):\n\n" +
    license + "\n\n" +
    "Cómo activarla: abrí MV Kobra AI y pegala en la pantalla de activación.\n" +
    "Descarga del instalador para Windows:\n" +
    "https://github.com/vieraschiavi/mv-kobra-ai-releases/releases/latest/download/MVKobraAI_Setup.exe\n\n" +
    "Guardá este mail: es tu comprobante de activación.\n" +
    "Nº de operación: " + paymentId + "\n\n" +
    "Cualquier duda, respondé este mail.";
  const asunto = "Tu licencia de MV Kobra AI (plan " + plan + ")";
  // Dos envíos separados a propósito, no uno con dos destinatarios. Con el
  // remitente compartido de prueba (`onboarding@resend.dev`) Resend entrega
  // SOLO a la casilla del titular de la cuenta y rechaza el resto: mandados
  // juntos, ese rechazo se llevaba puesta también la copia al dueño y nadie
  // quedaba con la licencia en la mano. Separados, el dueño la recibe siempre
  // y puede reenviarla mientras el dominio propio no esté verificado.
  const dueno = await enviarUno(clave, AVISOS_AL_DUENO, asunto, cuerpo);
  const comprador = email ? await enviarUno(clave, email, asunto, cuerpo) : false;
  return { comprador: comprador, dueno: dueno };
}

// La URL es pública y no exige nada: repetir el aviso de un pago viejo mandaba
// el mail otra vez, sin límite, al comprador y al dueño. Tres por hora cubren
// los reintentos de MercadoPago.
function permitirMail(paymentId) {
  return permitir("webhook-mp-mail:" + paymentId, 3, 3600).ok;
}

module.exports = async (req, res) => {
  // MercadoPago espera un 200 rápido; si no, reintenta. Todo lo que sale mal
  // acá se loguea y se responde 200 igual, EXCEPTO los errores nuestros
  // transitorios (ver más abajo), donde el reintento de MercadoPago es
  // justamente lo que queremos.
  if (!limitar(req, res, "webhook-mp", 120, 60)) return;

  const paymentId = idDePago(req);
  if (!paymentId) { res.status(200).json({ ok: true, ignorado: true }); return; }

  const token = process.env.MP_ACCESS_TOKEN;
  if (!token) {
    console.error("webhook-mp: falta MP_ACCESS_TOKEN, no se puede verificar el pago", paymentId);
    // 500 a propósito: MercadoPago reintenta, y para cuando alguien cargue la
    // variable el aviso todavía puede llegar. Un 200 acá perdería el pago.
    res.status(500).json({ error: "no_token" });
    return;
  }

  try {
    const r = await fetch("https://api.mercadopago.com/v1/payments/" + paymentId, {
      headers: { Authorization: "Bearer " + token },
    });
    const data = await r.json();
    if (!r.ok) {
      console.error("webhook-mp: mercadopago respondió error al releer el pago",
                    paymentId, r.status, data);
      // Idem: dejar que reintente en vez de dar el pago por perdido.
      res.status(502).json({ error: "mp_error" });
      return;
    }

    if (!esDeKobra(data)) {
      // De otro producto cobrado con la misma cuenta: no es nuestro. Queda en
      // el log por si un pago de Kobra cayera acá por el monto.
      console.error("webhook-mp: pago que no es de Kobra, se ignora:", paymentId);
      res.status(200).json({ ok: true, ignorado: true });
      return;
    }

    // Plata que se va DESPUÉS de haber entregado la licencia. Las licencias
    // son JWT sin estado y se validan sin red (RS256, ver _license.js), así
    // que revocarlas de verdad exigiría una lista de revocación y un chequeo
    // online — otra arquitectura, y una decisión que no se toma acá.
    //
    // Lo que sí se puede cerrar es que hoy no se entera NADIE: el aviso caía
    // en el `else` de abajo y se respondía 200 como si nada. Un cliente
    // compraba Starter (365 días), pedía contracargo a los 20, y seguía
    // usando el producto 345 días más con la plata devuelta.
    if (["refunded", "charged_back", "cancelled"].includes(data.status)) {
      const monto = data.transaction_amount;
      const email = (data.payer && data.payer.email) || "desconocido";
      const plan = (data.metadata && data.metadata.plan) || "desconocido";
      console.error("webhook-mp: PLATA DEVUELTA sobre un pago ya entregado —",
                    "la licencia sigue siendo válida y hay que resolverlo a mano.",
                    "estado:", data.status, "payment_id:", paymentId,
                    "plan:", plan, "monto:", monto, "email:", email);
      const clave = process.env.RESEND_API_KEY;
      if (!clave || !permitirMail(paymentId)) {
        // Sin mail, o el mismo aviso repetido más de la cuenta: queda el log.
      } else if (esServicio(plan)) {
      if (clave && esServicio(plan) && permitirMail(paymentId)) {
        // Un pago de soporte nunca emitió licencia: no hay nada que revisar
        // del lado del programa, solo que ese mes de soporte quedó sin pagar.
        await enviarUno(clave, AVISOS_AL_DUENO,
          `MV Kobra AI · ${data.status} — pago de soporte ${paymentId}`,
          `MercadoPago informó "${data.status}" sobre un pago de ${SERVICIOS[plan].title}.\n\n` +
          `Nº de operación: ${paymentId}\nMonto: ${monto}\nComprador: ${email}\n\n` +
          "Ese pago no emitió licencia. El cliente queda sin ese mes de soporte pago.");
      } else {
      } else if (clave && !esServicio(plan) && permitirMail(paymentId)) {
        await enviarUno(clave, AVISOS_AL_DUENO,
          `MV Kobra AI · ${data.status} — revisar licencia del pago ${paymentId}`,
          `MercadoPago informó "${data.status}" sobre un pago que ya recibió licencia.\n\n` +
          `Nº de operación: ${paymentId}\nPlan: ${plan}\nMonto: ${monto}\n` +
          `Comprador: ${email}\n\n` +
          "La licencia emitida sigue siendo válida hasta su vencimiento: se " +
          "firma con RS256 y se valida sin conexión, así que no hay forma de " +
          "desactivarla a distancia. Si corresponde, contactá al comprador.");
      }
      res.status(200).json({ ok: true, status: data.status, avisado: true });
      return;
    }

    if (data.status !== "approved") {
      // Pendiente, rechazado, en proceso: nada que emitir todavía. Cuando se
      // apruebe, MercadoPago manda otro aviso.
      res.status(200).json({ ok: true, status: data.status });
      return;
    }

    const plan = (data.metadata && data.metadata.plan) || null;
    const email = (data.payer && data.payer.email) || null;

    // Soporte mensual y otros servicios: se cobran, no se licencian. Antes
    // de mirar el secreto, porque no hace falta firmar nada.
    if (esServicio(plan)) {
      if (!permitirMail(paymentId)) {
        res.status(200).json({ ok: true, license: false, servicio: plan, repetido: true });
        return;
      }
      const r = await avisarServicio(email, plan, paymentId, data.date_approved);
      res.status(200).json({ ok: true, license: false, servicio: plan,
                             hasta: r.hasta, enviado: r.comprador, avisado_dueno: r.dueno });
      return;
    }

    // Ver `puedeFirmar()`: preguntar solo por el secreto HS256 dejaba sin
    // licencia los deploys que usan RS256, que es el camino recomendado.
    const secret = secretoActivo();
    if (!puedeFirmar()) {
      console.error("webhook-mp: PAGO APROBADO SIN SECRETO DE LICENCIA CONFIGURADO —",
                    "hay que emitir a mano. payment_id:", paymentId, "plan:", plan,
                    "email:", email);
      res.status(200).json({ ok: true, license: false, motivo: "sin_secreto" });
      return;
    }

    let license;
    try {
      license = sign({ plan: plan, pid: paymentId, email: email,
                       desde: data.date_approved }, secret);
    } catch (e) {
      console.error("webhook-mp: PAGO APROBADO DE UN PLAN NO LICENCIABLE —",
                    "hay que resolverlo a mano. payment_id:", paymentId, "plan:", plan,
                    "email:", email);
      res.status(200).json({ ok: true, license: false, motivo: "plan_no_licenciable" });
      return;
    }

    if (vencida(license)) {
      res.status(200).json({ ok: true, license: false, motivo: "licencia_vencida" });
      return;
    }
    if (!permitirMail(paymentId)) {
      res.status(200).json({ ok: true, license: true, repetido: true });
      return;
    }

    const enviado = await enviarLicencia(email, plan, paymentId, license);
    if (!enviado.comprador) {
      // Sin mail configurado, o con el remitente de prueba de Resend (que solo
      // entrega al titular de la cuenta), o si el envío falló: la licencia NO
      // se pierde. Queda en el log de la función, que es recuperable, y si al
      // menos salió la copia al dueño, ya está en su casilla para reenviar.
      console.error("webhook-mp: licencia emitida pero NO enviada al comprador —",
                    "recuperar de acá. payment_id:", paymentId, "plan:", plan,
                    "email:", email, "copia_al_dueno:", enviado.dueno,
                    "license:", license);
    }
    res.status(200).json({ ok: true, license: true,
                           enviado: enviado.comprador, avisado_dueno: enviado.dueno });
  } catch (e) {
    console.error("webhook-mp: excepción procesando el aviso", paymentId, e);
    res.status(500).json({ error: "exception" });
  }
};

module.exports.idDePago = idDePago;
