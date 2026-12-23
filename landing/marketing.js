// © 2026 Martín Viera. Todos los derechos reservados.

// Capa de marketing del sitio: medición, atribución y los canales de contacto
// que dependen de datos del dueño (ver `landing/marketing-config.js`).
//
// El sitio no medía NADA: ni una analítica, ni de qué campaña venía cada
// pedido de demo. Con la estrategia comercial apoyada en LinkedIn y en mail
// frío, eso es no saber qué canal trae clientes. Esto resuelve tres cosas:
//
//   1. Atribución propia, sin depender de terceros: la UTM con la que llega el
//      visitante se guarda (30 días) y viaja con cada formulario al mail y al
//      registro de pedidos (`api/solicitar-demo.js`). Sin UTM, el origen sale
//      del referrer (google/organic, linkedin/social, sitio/referral). Funciona
//      aunque no se configure ninguna analítica.
//   2. Analítica opcional (GA4, Clarity, LinkedIn Insight, Vercel): se carga
//      SOLO si el dueño puso el ID. Vacío = no se pide nada a nadie.
//   3. WhatsApp y agenda: el botón aparece solo con un número real cargado.
//      Se vende un negociador por WhatsApp; no se podía escribir por WhatsApp.
(function () {
  "use strict";

  var DIAS_UTM = 30;
  var CLAVES_UTM = ["source", "medium", "campaign", "content", "term"];

  function texto(v) { return typeof v === "string" ? v.trim() : ""; }

  // ── Origen de la visita (puro: se prueba en api/marketing-atribucion.test.js)
  // Sin UTM, el que llegaba desde Google o desde un post de LinkedIn quedaba
  // como "directo", y el canal orgánico no aparecía en ningún pedido de demo.
  // El referrer dice de dónde vino. [host, source, medium]; el primero que
  // coincide gana (por eso Gmail va antes que Google).
  var CONOCIDOS = [
    [/^mail\.google\.com$|^com\.google\.android\.gm$/, "gmail", "email"],
    [/^outlook\.(live|office|office365)\.com$/, "outlook", "email"],
    [/(^|\.)google\.(com|[a-z]{2})(\.[a-z]{2})?$|^com\.google\.android\.googlequicksearchbox$/, "google", "organic"],
    [/(^|\.)bing\.com$/, "bing", "organic"],
    [/(^|\.)duckduckgo\.com$/, "duckduckgo", "organic"],
    [/(^|\.)yahoo\.(com|[a-z]{2})(\.[a-z]{2})?$/, "yahoo", "organic"],
    [/(^|\.)ecosia\.org$/, "ecosia", "organic"],
    [/^search\.brave\.com$/, "brave", "organic"],
    [/(^|\.)linkedin\.com$|^lnkd\.in$|^com\.linkedin\.android$/, "linkedin", "social"],
    [/(^|\.)facebook\.com$|^fb\.me$|^com\.facebook\.katana$/, "facebook", "social"],
    [/(^|\.)instagram\.com$|^com\.instagram\.android$/, "instagram", "social"],
    [/^t\.co$|(^|\.)(x|twitter)\.com$/, "x", "social"],
    [/(^|\.)youtube\.com$|^youtu\.be$/, "youtube", "social"],
    [/(^|\.)whatsapp\.com$|^com\.whatsapp$/, "whatsapp", "social"]
  ];

  /** Host del referrer, sin www. Solo http(s) y apps de Android. */
  function hostDe(referrer) {
    var m = /^(?:https?|android-app):\/\/(?:[^\/?#@]*@)?([^\/?#:]+)/i.exec(texto(referrer));
    return m ? m[1].toLowerCase().replace(/^www\./, "") : "";
  }

  function esPropio(host, hostPropio) {
    var propio = texto(hostPropio).toLowerCase().replace(/^www\./, "");
    return host === propio || /(^|\.)mvkobranzaia\.com$/.test(host);
  }

  /** {source, medium} de un referrer externo; {} si es propio, vacío o raro. */
  function origenDelReferrer(referrer, hostPropio) {
    var host = hostDe(referrer);
    if (!host || esPropio(host, hostPropio)) return {};
    for (var i = 0; i < CONOCIDOS.length; i++) {
      if (CONOCIDOS[i][0].test(host)) return { source: CONOCIDOS[i][1], medium: CONOCIDOS[i][2] };
    }
    // El mismo alfabeto y largo que acepta api/solicitar-demo.js.
    var source = host.replace(/[^A-Za-z0-9._\-+]/g, "").slice(0, 80);
    return source ? { source: source, medium: "referral" } : {};
  }

  function vigente(g, ahora) {
    return !!(g && g.utm && typeof g.utm === "object" && typeof g.ts === "number" &&
              g.ts <= ahora && ahora - g.ts < DIAS_UTM * 864e5);
  }

  /**
   * Qué origen se le asigna a esta visita y qué guardar.
   *   1. La UTM de la URL, siempre.
   *   2. Una campaña con UTM guardada (30 días): el que entra por un post y
   *      pide la demo dos días después desde el buscador sigue contando para
   *      el post.
   *   3. El referrer externo. Se guarda marcado `auto`, y un referrer más
   *      nuevo lo reemplaza; una UTM también.
   *   4. Lo deducido antes (30 días): el que vuelve tecleando la dirección.
   */
  function resolverUtm(o) {
    var deUrl = o.deUrl || {};
    if (Object.keys(deUrl).length) return { utm: deUrl, guardar: { utm: deUrl, ts: o.ahora } };
    var g = vigente(o.guardado, o.ahora) ? o.guardado : null;
    if (g && !g.auto) return { utm: g.utm, guardar: null };
    var ref = origenDelReferrer(o.referrer, o.hostPropio);
    if (ref.source) return { utm: ref, guardar: { utm: ref, ts: o.ahora, auto: true } };
    return { utm: g ? g.utm : {}, guardar: null };
  }

  if (typeof window === "undefined") {
    module.exports = { origenDelReferrer: origenDelReferrer, resolverUtm: resolverUtm, DIAS_UTM: DIAS_UTM };
    return;
  }

  var C = window.KOBRA_MKT || {};
  function si(re, v) { v = texto(v); return re.test(v) ? v : ""; }
  function https(v) { v = texto(v); return /^https:\/\/[^\s"'<>]+$/.test(v) ? v : ""; }
  function entero(v, d) { var n = parseInt(v, 10); return isFinite(n) && n >= 0 ? n : d; }

  // Cada valor se valida: un ID mal pegado no tiene que inyectar nada raro en
  // una URL de script, y un número con letras no es un WhatsApp.
  var cfg = {
    ga4: si(/^G-[A-Z0-9]{4,20}$/, C.ga4),
    clarity: si(/^[a-z0-9]{6,20}$/, C.clarity),
    linkedinPartnerId: si(/^\d{3,12}$/, C.linkedinPartnerId),
    vercelAnalytics: C.vercelAnalytics === true,
    whatsapp: si(/^\d{8,15}$/, String(C.whatsapp || "").replace(/[\s+()-]/g, "")),
    agenda: https(C.agenda),
    linkedin: https(C.linkedin),
    youtube: https(C.youtube),
    cupos: entero(C.fundadores && C.fundadores.cupos, 5),
    tomados: entero(C.fundadores && C.fundadores.tomados, 0)
  };
  window.kobraMkt = cfg;

  // ── Atribución ────────────────────────────────────────────────────────────
  function guardar(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* bloqueado: sin memoria */ } }
  function leer(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }

  function utmDeLaUrl() {
    var out = {};
    try {
      var p = new URLSearchParams(location.search);
      CLAVES_UTM.forEach(function (k) {
        var v = (p.get("utm_" + k) || "").replace(/[^A-Za-z0-9._\-+]/g, "").slice(0, 80);
        if (v) out[k] = v;
      });
    } catch (e) { /* navegador sin URLSearchParams: queda sin UTM */ }
    return out;
  }

  // Ver resolverUtm arriba: UTM de la URL > campaña guardada > referrer.
  var guardado = null;
  try { guardado = JSON.parse(leer("kobra_utm") || "null"); } catch (e) { guardado = null; }
  var origen = resolverUtm({ deUrl: utmDeLaUrl(), referrer: document.referrer,
                             hostPropio: location.hostname, guardado: guardado, ahora: Date.now() });
  if (origen.guardar) guardar("kobra_utm", JSON.stringify(origen.guardar));
  var utm = origen.utm;
  window.kobraUtm = function () { return utm; };

  // ── Eventos ───────────────────────────────────────────────────────────────
  // Un nombre por acción que importa para el embudo: pedir_demo,
  // click_plan_<plan>, click_whatsapp, click_agenda, fundadores_postular,
  // consulta_enviada, calculadora_uso. Se mandan a lo que esté cargado.
  window.kobraEvento = function (nombre, datos) {
    var d = datos || {};
    try {
      if (typeof window.gtag === "function") window.gtag("event", nombre, d);
      if (typeof window.va === "function") window.va("event", { name: nombre, data: d });
      if (typeof window.lintrk === "function" && nombre === "pedir_demo_enviado") {
        window.lintrk("track", {});
      }
    } catch (e) { /* la medición nunca puede romper el formulario */ }
  };
  document.addEventListener("click", function (ev) {
    var el = ev.target && ev.target.closest && ev.target.closest("[data-evento]");
    if (el) window.kobraEvento(el.getAttribute("data-evento"), { pagina: location.pathname });
  }, true);

  // ── Analítica opcional ────────────────────────────────────────────────────
  function cargar(src) {
    var s = document.createElement("script");
    s.async = true;
    s.src = src;
    document.head.appendChild(s);
  }
  if (cfg.ga4) {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", cfg.ga4);
    cargar("https://www.googletagmanager.com/gtag/js?id=" + cfg.ga4);
  }
  if (cfg.clarity) {
    window.clarity = window.clarity || function () {
      (window.clarity.q = window.clarity.q || []).push(arguments);
    };
    cargar("https://www.clarity.ms/tag/" + cfg.clarity);
  }
  if (cfg.linkedinPartnerId) {
    window._linkedin_partner_id = cfg.linkedinPartnerId;
    window._linkedin_data_partner_ids = [cfg.linkedinPartnerId];
    if (!window.lintrk) {
      window.lintrk = function (a, b) { window.lintrk.q.push([a, b]); };
      window.lintrk.q = [];
    }
    cargar("https://snap.licdn.com/li.lms-analytics/insight.min.js");
  }
  if (cfg.vercelAnalytics) {
    window.va = window.va || function () { (window.vaq = window.vaq || []).push(arguments); };
    cargar("/_vercel/insights/script.js");
  }

  // ── Contacto: WhatsApp, agenda, redes y cupos ─────────────────────────────
  var MSJ_WA = {
    es: "Hola, vengo de la web de MV Kobra AI y quiero saber más.",
    pt: "Olá, vim do site da MV Kobra AI e quero saber mais.",
    en: "Hi, I found MV Kobra AI on the website and would like to know more."
  };
  var ETIQUETA_WA = { es: "Escribinos por WhatsApp", pt: "Fale conosco no WhatsApp",
                      en: "Message us on WhatsApp" };
  function idioma() { return (document.documentElement.lang || "es").slice(0, 2); }

  function linkWhatsapp() {
    return "https://wa.me/" + cfg.whatsapp + "?text=" +
      encodeURIComponent(MSJ_WA[idioma()] || MSJ_WA.es);
  }

  /** Agrega la UTM del visitante al link de agenda: Cal.com la registra. */
  function conUtm(url) {
    var partes = [];
    CLAVES_UTM.forEach(function (k) {
      if (utm[k]) partes.push("utm_" + k + "=" + encodeURIComponent(utm[k]));
    });
    if (!partes.length) return url;
    return url + (url.indexOf("?") < 0 ? "?" : "&") + partes.join("&");
  }

  function botonWhatsapp() {
    var estilo = document.createElement("style");
    estilo.textContent =
      ".wa-flot{position:fixed;right:18px;bottom:18px;z-index:60;width:56px;height:56px;" +
      "border-radius:50%;background:#25d366;display:grid;place-items:center;" +
      "box-shadow:0 8px 24px rgba(0,0,0,.28);transition:transform .15s}" +
      ".wa-flot:hover,.wa-flot:focus-visible{transform:scale(1.07)}" +
      ".wa-flot:focus-visible{outline:3px solid #f2b441;outline-offset:3px}" +
      "@media print{.wa-flot{display:none}}";
    document.head.appendChild(estilo);
    var a = document.createElement("a");
    a.className = "wa-flot";
    a.target = "_blank";
    a.rel = "noopener";
    a.setAttribute("data-evento", "click_whatsapp");
    a.innerHTML = '<svg width="30" height="30" viewBox="0 0 24 24" fill="#fff" aria-hidden="true">' +
      '<path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2' +
      'l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1' +
      'l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.6-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5' +
      '-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 11.9 11.9 0 0 0 4.6 4' +
      'c1.7.7 2.4.8 3.2.7.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3z"/></svg>';
    // El texto y el idioma se arman al tocar, no al cargar: el visitante pudo
    // cambiar de idioma con el selector de arriba.
    function actualizar() {
      a.href = linkWhatsapp();
      a.setAttribute("aria-label", ETIQUETA_WA[idioma()] || ETIQUETA_WA.es);
    }
    actualizar();
    a.addEventListener("pointerdown", actualizar);
    a.addEventListener("focus", actualizar);
    document.body.appendChild(a);
  }

  function alListo(fn) {
    if (document.readyState !== "loading") fn();
    else document.addEventListener("DOMContentLoaded", fn);
  }

  alListo(function () {
    document.querySelectorAll("[data-agenda]").forEach(function (a) {
      if (!cfg.agenda) return;
      a.href = conUtm(cfg.agenda);
      a.target = "_blank";
      a.rel = "noopener";
      a.hidden = false;
      if (!a.hasAttribute("data-evento")) a.setAttribute("data-evento", "click_agenda");
    });
    ["linkedin", "youtube"].forEach(function (red) {
      document.querySelectorAll('[data-social="' + red + '"]').forEach(function (a) {
        if (!cfg[red]) return;
        a.href = cfg[red];
        a.target = "_blank";
        a.rel = "noopener me";
        a.hidden = false;
      });
    });
    if (cfg.whatsapp) {
      botonWhatsapp();
      document.querySelectorAll("[data-whatsapp]").forEach(function (a) {
        a.href = linkWhatsapp();
        a.target = "_blank";
        a.rel = "noopener";
        a.hidden = false;
        if (!a.hasAttribute("data-evento")) a.setAttribute("data-evento", "click_whatsapp");
      });
    }
    // Cupos del Programa Fundadores: escasez real, la que dice la config.
    var quedan = Math.max(0, cfg.cupos - cfg.tomados);
    document.querySelectorAll("[data-cupos-quedan]").forEach(function (n) { n.textContent = String(quedan); });
    document.querySelectorAll("[data-cupos-total]").forEach(function (n) { n.textContent = String(cfg.cupos); });
    if (quedan === 0) {
      document.querySelectorAll("[data-fundadores]").forEach(function (n) { n.classList.add("agotado"); });
    }
  });
})();
