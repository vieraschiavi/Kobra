// © 2026 Martín Viera. Todos los derechos reservados.

// Datos de marketing que SOLO tiene el dueño. Es el único archivo que hay que
// tocar para prenderlos: se edita, se commitea y se deploya.
//
// Vacío = esa pieza no se carga ni se muestra. No hay valores de ejemplo a
// propósito: un ID de Google Analytics inventado manda las visitas a la
// cuenta de otro, y un WhatsApp inventado le abre un chat a un desconocido.
// `landing/marketing.js` valida cada valor y descarta el que no tenga la
// forma esperada.
window.KOBRA_MKT = {
  // Google Analytics 4: el "ID de medición" (G-XXXXXXXXXX).
  ga4: "",
  // Microsoft Clarity: el id del proyecto (grabaciones de sesión, gratis).
  clarity: "",
  // LinkedIn Insight Tag: el "Partner ID" (solo números).
  linkedinPartnerId: "",
  // Vercel Web Analytics: true SOLO después de activarlo en el panel de
  // Vercel (Analytics → Enable). Es de primera parte y sin cookies.
  vercelAnalytics: false,

  // WhatsApp en formato internacional, solo dígitos: 598 + número sin el 0.
  whatsapp: "",
  // Link de agenda para la demo de 20 minutos (Cal.com o Calendly), https.
  agenda: "",
  // Perfiles públicos (https). Aparecen en el pie de la página.
  linkedin: "",
  youtube: "",

  // Programa Clientes Fundadores: cuántos cupos hay y cuántos ya se tomaron.
  // La página muestra "quedan cupos − tomados". Se actualiza a mano cuando
  // firma un fundador: la escasez tiene que ser real.
  fundadores: { cupos: 5, tomados: 0 }
};
