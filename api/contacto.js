// © 2026 Martín Viera. Todos los derechos reservados.

// Buzón de contacto de la landing.
//
// Antes el formulario de contacto armaba un `mailto:` y abría el cliente de
// correo del visitante. Eso pierde leads de tres formas: el que entra desde el
// celular sin app de correo configurada no puede mandar nada, el que la tiene
// ve un borrador y lo abandona, y ninguno de los dos queda registrado en
// ningún lado. Ahora la consulta llega por mail al dueño, con `reply_to` del
// visitante y firmada con la campaña que lo trajo (`_origen.js`).
//
// Si este endpoint falla (sin RESEND_API_KEY, proveedor caído), el formulario
// vuelve al `mailto:` de antes: el visitante nunca queda sin forma de escribir.
const { limitar } = require("./_ratelimit");
const { campo, pareceMail, DESTINO, remitente } = require("./solicitar-demo");
const origenes = require("./_origen");

const MAX = { nombre: 120, email: 160, tel: 40, asunto: 160, pregunta: 3000 };
const OBLIGATORIOS = ["nombre", "email", "pregunta"];

/**
 * Texto de varias líneas para el CUERPO del mail.
 *
 * A diferencia de `campo`, conserva los saltos de línea: la pregunta es un
 * párrafo y aplanarla la vuelve ilegible. Es seguro porque el cuerpo no es una
 * cabecera; el asunto, que sí lo es, se arma solo con campos pasados por `campo`.
 */
function parrafo(v, tope) {
  if (typeof v !== "string") return "";
  return v.replace(/\r\n?/g, "\n")
          // eslint-disable-next-line no-control-regex
          .replace(/[\u0000-\u0008\u000b-\u001f\u007f]+/g, " ")
          .replace(/\n{3,}/g, "\n\n")
          .trim().slice(0, tope);
}

/** Datos limpios del formulario. Pura: no toca red ni variables de entorno. */
function leerFormulario(body) {
  const b = body && typeof body === "object" ? body : {};
  return {
    nombre: campo(b.nombre, MAX.nombre),
    email: campo(b.email, MAX.email),
    tel: campo(b.tel, MAX.tel),
    asunto: campo(b.asunto, MAX.asunto),
    pregunta: parrafo(b.pregunta, MAX.pregunta),
    origen: origenes.normalizar(b.origen),
    // Campo trampa: invisible para una persona, los bots lo completan.
    trampa: typeof b.web === "string" && b.web.trim() !== "",
  };
}

function armarMail(d) {
  const asunto = `Consulta · ${d.asunto || "sin asunto"} · ${d.nombre}`.slice(0, 200);
  const texto =
    "Consulta desde el buzón de mvkobranzaia.com\n\n" +
    `Nombre:   ${d.nombre}\n` +
    `Mail:     ${d.email}\n` +
    `Teléfono: ${d.tel || "-"}\n` +
    `Asunto:   ${d.asunto || "-"}\n` +
    `Origen:   ${origenes.resumen(d.origen)}\n\n` +
    `Consulta:\n${d.pregunta}\n\n` +
    "Respondé a este mail y le llega directo a quien consultó.";
  return { asunto, texto };
}

module.exports = async function handler(req, res) {
  if (req.method !== "POST") {
    res.status(405).json({ error: "metodo_no_permitido" });
    return;
  }
  // Mismo freno que el pedido de demo: un formulario público que dispara
  // mails sin límite es un amplificador de spam. `limitar` devuelve true
  // cuando PERMITE.
  if (!limitar(req, res, "contacto", 5, 3600)) return;

  const d = leerFormulario(req.body);

  // Un bot que completó la trampa recibe un 200 como si hubiera salido bien.
  // Con un error aprendería a esquivarla; así sigue mandando al vacío.
  if (d.trampa) {
    res.status(200).json({ ok: true });
    return;
  }

  const faltan = OBLIGATORIOS.filter((k) => !d[k]);
  if (faltan.length) {
    res.status(400).json({ error: "faltan_campos", campos: faltan });
    return;
  }
  if (!pareceMail(d.email)) {
    res.status(400).json({ error: "email_invalido" });
    return;
  }

  const clave = process.env.RESEND_API_KEY;
  if (!clave) {
    // 503: falta configurarlo, no está roto. El formulario cae al `mailto:`.
    console.error("contacto: falta RESEND_API_KEY; consulta NO enviada de", d.email);
    res.status(503).json({ error: "sin_configurar", contacto: DESTINO });
    return;
  }

  const { asunto, texto } = armarMail(d);
  try {
    const r = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: "Bearer " + clave,
                 "Content-Type": "application/json" },
      body: JSON.stringify({ from: remitente(), to: [DESTINO], reply_to: d.email,
                             subject: asunto, text: texto }),
    });
    if (!r.ok) {
      // La consulta queda en el log para no perderla del todo.
      console.error("contacto: Resend rechazó el envío", r.status, await r.text(),
                    "| consulta de", d.email, "|", JSON.stringify({ ...d, trampa: undefined }));
      res.status(502).json({ error: "no_se_pudo_enviar", contacto: DESTINO });
      return;
    }
  } catch (e) {
    console.error("contacto: excepción al enviar", e, "| consulta de", d.email);
    res.status(502).json({ error: "no_se_pudo_enviar", contacto: DESTINO });
    return;
  }

  res.status(200).json({ ok: true });
};

module.exports.leerFormulario = leerFormulario;
module.exports.armarMail = armarMail;
module.exports.parrafo = parrafo;
module.exports.MAX = MAX;
