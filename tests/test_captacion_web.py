# © 2026 Martín Viera. Todos los derechos reservados.

"""La web tiene que capturar y atribuir cada lead, y dejarse encontrar.

Lo que se fija acá salió de una auditoría del sitio en vivo (diciembre 2026),
antes de salir a buscar clientes por LinkedIn y por email:

* No había analítica de ningún tipo, así que no se podía saber qué canal
  traía visitas ni cuál convertía.
* `/robots.txt` y `/sitemap.xml` respondían 404, y no había datos
  estructurados.
* El buzón de contacto era un `mailto:`. El que entraba desde el celular sin
  una app de correo configurada no podía escribir, y ninguna consulta quedaba
  registrada.
* La sección de reseñas decía que no había clientes y no ofrecía nada a
  cambio. Ahora presenta el Programa Clientes Fundadores.

Cada test protege una de esas piezas para que un cambio futuro no la saque
sin que nadie lo note.
"""
import json
import os
import re
import xml.etree.ElementTree as ET

import pytest

from backend_venta.licencias import PLANES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VARIANTES = {"es": "landing/index.html", "en": "landing/en/index.html",
             "pt": "landing/pt/index.html"}
PUBLICAS = [*VARIANTES.values(), "landing/pedir-demo.html", "landing/descarga.html"]
ANALITICA = '<script defer src="/_vercel/insights/script.js"></script>'
ATRIBUCION = '<script defer src="/landing/atribucion.js"></script>'
# Plan de la oferta en schema.org -> clave en backend_venta.licencias.PLANES.
OFERTA_A_PLAN = {"Básico": "basico", "Basic": "basico", "Starter": "starter",
                 "Pro": "pro"}


def _leer(rel: str) -> str:
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def _vercel() -> dict:
    return json.loads(_leer("vercel.json"))


def _jsonld(rel: str) -> dict:
    bloques = re.findall(r'<script type="application/ld\+json">(.*?)</script>',
                         _leer(rel), re.S)
    assert len(bloques) == 1, f"{rel}: se esperaba un bloque JSON-LD, hay {len(bloques)}"
    return json.loads(bloques[0])


def _app(datos: dict) -> dict:
    apps = [n for n in datos["@graph"] if n["@type"] == "SoftwareApplication"]
    assert len(apps) == 1
    return apps[0]


# ---------------------------------------------------------------------------
# SEO técnico
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("ruta,archivo", [("/robots.txt", "/landing/robots.txt"),
                                          ("/sitemap.xml", "/landing/sitemap.xml")])
def test_robots_y_sitemap_se_publican_en_la_raiz(ruta, archivo):
    reglas = {r["source"]: r["destination"] for r in _vercel()["rewrites"]}
    assert reglas.get(ruta) == archivo, f"{ruta} vuelve a dar 404"
    assert os.path.isfile(os.path.join(ROOT, archivo.lstrip("/")))


def test_robots_deja_indexar_el_sitio_y_tapa_la_api():
    texto = _leer("landing/robots.txt")
    lineas = [x.strip() for x in texto.splitlines()]
    assert "Allow: /" in lineas
    assert "Disallow: /" not in lineas, "robots.txt bloquea el sitio entero"
    assert "Disallow: /api/" in lineas
    assert "Sitemap: https://mvkobranzaia.com/sitemap.xml" in lineas


def test_el_sitemap_lista_las_tres_variantes_con_sus_alternativas():
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9",
          "x": "http://www.w3.org/1999/xhtml"}
    raiz = ET.fromstring(_leer("landing/sitemap.xml"))
    urls = {u.find("s:loc", ns).text: u for u in raiz.findall("s:url", ns)}
    for loc in ("https://mvkobranzaia.com/", "https://mvkobranzaia.com/en/",
                "https://mvkobranzaia.com/pt/", "https://mvkobranzaia.com/pedir-demo"):
        assert loc in urls, f"falta {loc} en el sitemap"
    for loc in ("https://mvkobranzaia.com/", "https://mvkobranzaia.com/en/",
                "https://mvkobranzaia.com/pt/"):
        idiomas = {a.get("hreflang") for a in urls[loc].findall("x:link", ns)}
        assert {"es", "pt", "en", "x-default"} <= idiomas, f"{loc}: {idiomas}"


def test_la_csp_no_cambio_para_meter_analitica():
    # La analítica es del mismo dominio. Abrir la CSP a un tercero rompería
    # tests/test_seguridad.py y la promesa de no cargar scripts ajenos.
    csp = next(h["value"] for regla in _vercel()["headers"] for h in regla["headers"]
               if h["key"].lower() == "content-security-policy")
    script_src = re.search(r"script-src([^;]*)", csp).group(1)
    assert "https:" not in script_src and "http:" not in script_src, script_src


# ---------------------------------------------------------------------------
# Datos estructurados
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("lang,rel", VARIANTES.items())
def test_el_jsonld_parsea_y_declara_el_idioma_de_su_pagina(lang, rel):
    app = _app(_jsonld(rel))
    assert app["name"] == "MV Kobra AI"
    assert app["inLanguage"] == lang


def test_cada_variante_describe_el_producto_en_su_idioma():
    descripciones = {lang: _app(_jsonld(rel))["description"]
                     for lang, rel in VARIANTES.items()}
    assert len(set(descripciones.values())) == 3, descripciones


@pytest.mark.parametrize("rel", VARIANTES.values())
def test_los_precios_del_jsonld_son_los_que_se_cobran(rel):
    # Un precio en los resultados de Google distinto del que cobra el checkout
    # es el mismo error que test_precios_coherentes.py vino a cerrar.
    ofertas = _app(_jsonld(rel))["offers"]
    assert {o["priceCurrency"] for o in ofertas} == {"USD"}
    for o in ofertas:
        plan = OFERTA_A_PLAN[o["name"]]
        assert float(o["price"]) == PLANES[plan]["precio"], f"{rel}: {o}"
    assert {OFERTA_A_PLAN[o["name"]] for o in ofertas} == {"basico", "starter", "pro"}


# ---------------------------------------------------------------------------
# Analítica y atribución
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("rel", PUBLICAS)
def test_las_paginas_publicas_cargan_la_analitica_del_mismo_dominio(rel):
    html = _leer(rel)
    assert ANALITICA in html, f"{rel}: sin Vercel Web Analytics"
    cabeza = html[:html.index("</head>")]
    assert ANALITICA in cabeza, f"{rel}: la analítica quedó fuera del <head>"


@pytest.mark.parametrize("rel", [*VARIANTES.values(), "landing/pedir-demo.html"])
def test_las_paginas_con_formulario_firman_el_lead_con_su_campana(rel):
    html = _leer(rel)
    assert ATRIBUCION in html, f"{rel}: los leads llegan sin campaña"
    assert "kobraOrigen" in html, f"{rel}: el formulario no adjunta el origen"


def test_el_monitor_interno_no_mide_visitas():
    assert "_vercel/insights" not in _leer("landing/monitor.html")


# ---------------------------------------------------------------------------
# Buzón de contacto y Programa Fundadores
# ---------------------------------------------------------------------------
def test_el_buzon_manda_al_servidor_y_conserva_el_mailto_de_respaldo():
    html = _leer("landing/index.html")
    assert "fetch('/api/contacto'" in html, "el buzón volvió a ser solo un mailto"
    assert "mailtoContacto(c)" in html, "sin respaldo: un servidor caído pierde la consulta"
    assert 'name="web"' in html and 'class="hp"' in html, "sin campo trampa para bots"


def test_el_buzon_tiene_textos_en_los_tres_idiomas():
    html = _leer("landing/index.html")
    bloque = re.search(r"var TXT_CONTACTO=\{(.*?)\n\};", html, re.S).group(1)
    for lang in ("es", "pt", "en"):
        m = re.search(rf"\b{lang}:\{{(.*?)\}}", bloque, re.S)
        assert m, f"TXT_CONTACTO sin {lang}"
        for clave in ("env", "ok", "falta", "mail", "lim", "err"):
            assert re.search(rf"\b{clave}:\"[^\"]+\"", m.group(1)), f"{lang}.{clave}"


def test_el_texto_del_buzon_ya_no_promete_abrir_el_correo():
    html = _leer("landing/index.html")
    for clave in ("slc", "cfh"):
        visibles = re.findall(rf'data-i="{clave}">(.*?)</', html, re.S)
        traducidos = re.findall(rf'\b{clave}:"([^"]*)"', html)
        for texto in visibles + traducidos:
            assert "vieraschiavi@gmail.com" not in texto, f"{clave}: {texto}"
            assert not re.search(r"abre|opens|se abre", texto, re.I), f"{clave}: {texto}"


@pytest.mark.parametrize("rel", VARIANTES.values())
def test_el_programa_fundadores_esta_en_la_pagina_y_lleva_a_postularse(rel):
    html = _leer(rel)
    assert 'id="fundadores"' in html
    assert 'href="/pedir-demo?programa=fundadores"' in html


def test_el_programa_fundadores_no_promete_cifras_en_dolares():
    # La oferta es "Pro al precio del Básico". Un monto escrito acá queda viejo
    # el día que cambie la lista de precios, y en la landing no lo cuida nadie.
    html = _leer("landing/index.html")
    bloque = html[html.index('id="fundadores"'):html.index('data-i="rsubt"')]
    assert not re.search(r"US\$|USD|\$\s?\d", bloque), "cifra de precio en el bloque Fundadores"
    traducciones = re.findall(r'\b(fd\w+):"([^"]*)"', html)
    assert len(traducciones) >= 2 * 13, "faltan traducciones PT/EN del bloque Fundadores"
    for clave, texto in traducciones:
        assert not re.search(r"US\$|USD|\$\s?\d", texto), f"{clave}: {texto}"


def test_pedir_demo_reconoce_la_postulacion_y_la_manda_al_servidor():
    html = _leer("landing/pedir-demo.html")
    assert 'programa = "fundadores"' in html
    assert "programa: programa" in html
