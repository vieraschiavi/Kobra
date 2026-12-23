# © 2026 Martín Viera. Todos los derechos reservados.

"""La web vende, mide y no promete de más.

Auditoría de marketing de mvkobranzaia.com (diciembre 2026, con el auditor de
MV Cliente IA): 45/100. Medición 0: no había ninguna analítica ni forma de
saber de qué campaña venía un pedido de demo. Sin `robots.txt`, sin
`sitemap.xml`, sin datos estructurados, sin WhatsApp, y el buzón de contacto
abría el cliente de correo (`mailto:`), así que quien usa Gmail en el
navegador no mandaba nada.

Y la verificación de la copia contra el código encontró promesas que el
producto no cumple: "24/7" (el propio producto bloquea fuera de la franja
horaria), "sin internet: todo corre en la propia máquina" (la voz, el WhatsApp
y la IA usan internet), "manda el link de pago" (el link sale del portal).

Estos tests fijan el arreglo.
"""
import json
import os
import re
from urllib.parse import urlparse

from marketing import generar_paginas_idioma as gen

ROOT = gen.krutas.ROOT_REPO
LANDINGS = {"es": os.path.join(ROOT, "landing", "index.html"),
            "pt": os.path.join(ROOT, "landing", "pt", "index.html"),
            "en": os.path.join(ROOT, "landing", "en", "index.html")}


def _leer(*partes):
    with open(os.path.join(ROOT, *partes), encoding="utf-8") as f:
        return f.read()


def _vercel():
    return json.loads(_leer("vercel.json"))


def _ld(html):
    m = re.search(r'<script type="application/ld\+json" id="ld-json">(.*?)</script>', html, re.S)
    assert m, "falta el bloque de datos estructurados"
    return {n["@type"]: n for n in json.loads(m.group(1))["@graph"]}


# ---------------------------------------------------------------------------
# SEO técnico
# ---------------------------------------------------------------------------
def test_robots_y_sitemap_existen_y_se_sirven_en_la_raiz():
    rutas = {r["source"]: r["destination"] for r in _vercel()["rewrites"]}
    assert rutas.get("/robots.txt") == "/landing/robots.txt"
    assert rutas.get("/sitemap.xml") == "/landing/sitemap.xml"
    robots = _leer("landing", "robots.txt")
    assert "Disallow: /api/" in robots
    assert "Sitemap: https://mvkobranzaia.com/sitemap.xml" in robots


def test_el_sitemap_lista_las_tres_variantes_de_idioma():
    sitemap = _leer("landing", "sitemap.xml")
    for url in ("https://mvkobranzaia.com/", "https://mvkobranzaia.com/pt/",
                "https://mvkobranzaia.com/en/", "https://mvkobranzaia.com/pedir-demo"):
        assert f"<loc>{url}</loc>" in sitemap, url


def test_la_descripcion_entra_en_el_resultado_de_google():
    """El auditor marcó 186 caracteres; Google corta alrededor de 160."""
    for lang, ruta in LANDINGS.items():
        with open(ruta, encoding="utf-8") as f:
            html = f.read()
        desc = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
        assert len(desc) <= 160, f"{lang}: {len(desc)} caracteres"


def test_los_datos_estructurados_son_el_faq_que_ve_el_visitante():
    """Google exige que el FAQ de los datos estructurados sea el visible: una
    pregunta que está en uno y no en el otro es motivo de penalización."""
    maestro = _leer("landing", "index.html")
    for lang, ruta in LANDINGS.items():
        with open(ruta, encoding="utf-8") as f:
            html = f.read()
        faq_ld = [(q["name"], q["acceptedAnswer"]["text"]) for q in _ld(html)["FAQPage"]["mainEntity"]]
        assert faq_ld == gen.faq(maestro, lang), f"{lang}: el FAQ estructurado no es el visible"
        assert len(faq_ld) >= 6


def test_los_precios_estructurados_son_los_de_la_tarjeta():
    maestro = _leer("landing", "index.html")
    usd = re.search(r"var USD_BASE=\{(.*?)\};", maestro).group(1)
    precios_tarjeta = re.findall(r"p\d:\[(\d+)", usd)
    for lang, ruta in LANDINGS.items():
        with open(ruta, encoding="utf-8") as f:
            ofertas = _ld(f.read())["SoftwareApplication"]["offers"]
        assert [o["price"] for o in ofertas] == precios_tarjeta, lang
        assert all(o["priceCurrency"] == "USD" for o in ofertas)


# ---------------------------------------------------------------------------
# Medición y contacto
# ---------------------------------------------------------------------------
def test_la_config_de_marketing_no_trae_ids_ni_telefonos_inventados():
    """Un ID de analítica inventado manda las visitas a la cuenta de otro; un
    WhatsApp inventado le abre un chat a un desconocido."""
    config = _leer("landing", "marketing-config.js")
    for campo in ("ga4", "clarity", "linkedinPartnerId", "whatsapp", "agenda", "linkedin", "youtube"):
        assert re.search(rf'\b{campo}:\s*""', config), f"{campo} viene con un valor de fábrica"
    assert "vercelAnalytics: false" in config


def test_las_paginas_publicas_cargan_la_capa_de_marketing():
    for rel in (("landing", "index.html"), ("landing", "pt", "index.html"),
                ("landing", "en", "index.html"), ("landing", "pedir-demo.html")):
        html = _leer(*rel)
        assert '<script src="/landing/marketing-config.js"></script>' in html, rel
        assert '<script src="/landing/marketing.js" defer></script>' in html, rel


def test_la_csp_deja_cargar_cada_script_que_carga_marketing_js():
    """Si la CSP no lo permite, el navegador bloquea la analítica en silencio
    y el dueño cree que mide cuando no mide nada."""
    csp = _vercel()["headers"][0]["headers"][0]["value"]
    script_src = re.search(r"script-src ([^;]+)", csp).group(1).split()
    externos = re.findall(r'cargar\("(https://[^"?]+)', _leer("landing", "marketing.js"))
    assert externos, "no encontré los scripts externos de marketing.js"
    for url in externos:
        assert f"https://{urlparse(url).netloc}" in script_src, url


def test_el_buzon_de_contacto_manda_por_la_api_y_no_por_mailto():
    html = _leer("landing", "index.html")
    js = html[html.index("var cform="):html.index("// Reseñas: lista real")]
    assert "fetch('/api/solicitar-demo'" in js
    assert "tipo:'consulta'" in js
    assert "kobraUtm" in js, "la consulta no lleva la campaña de origen"
    assert '"?subject="' not in js and "'?subject='" not in js, "el buzón sigue abriendo mailto"


def test_pedir_demo_manda_tipo_y_campana_de_origen():
    html = _leer("landing", "pedir-demo.html")
    assert "tipo: TIPO" in html and "utm: window.kobraUtm" in html
    assert 'get("tipo") === "fundadores"' in html
    assert 'get("programa") === "fundadores"' in html, "se cortan los enlaces ya enviados"


def test_los_botones_que_importan_disparan_un_evento():
    html = _leer("landing", "index.html")
    for evento in ("pedir_demo", "fundadores_postular", "click_plan_pro", "click_plan_basico"):
        assert f'data-evento="{evento}"' in html, evento


# ---------------------------------------------------------------------------
# Programa Clientes Fundadores y promesas que se pueden cumplir
# ---------------------------------------------------------------------------
def test_la_seccion_fundadores_muestra_cupos_reales_y_lleva_a_postularse():
    html = _leer("landing", "index.html")
    seccion = html[html.index('<section id="fundadores"'):html.index('<section id="faq"')]
    assert "data-cupos-quedan" in seccion and "data-cupos-total" in seccion
    assert 'href="/pedir-demo?tipo=fundadores"' in seccion
    assert 'href="#fundadores"' in html, "el menú no lleva a la sección"


def test_la_web_no_promete_lo_que_el_producto_no_hace():
    """Verificado contra el código en diciembre de 2026 (ver docstring)."""
    for lang, ruta in LANDINGS.items():
        with open(ruta, encoding="utf-8") as f:
            html = f.read()
        for frase in ("24/7", "Sin internet: todo corre", "Sem internet", "runs offline: everything",
                      "manda el link de pago", "envia o link de pagamento", "sends the payment link",
                      "sin dormir nunca", "nunca dormir", "without ever sleeping"):
            assert frase not in html, f"{lang}: sigue prometiendo «{frase}»"
