# © 2026 Martín Viera. Todos los derechos reservados.
"""
La presentación para gerencia y la escena 3D del hero de la web.

Qué se cuida:
* Los archivos que linkea la web existen, tienen las 14 diapositivas y pesan
  poco para bajarlos.
* El deck no promete resultados: dice que es sintético y que somos nuevos, y
  sus precios son los mismos que los de la landing (si cambia un precio en la
  web y no en el deck, el gerente recibe dos números distintos).
* La cuenta de la diapositiva "¿Cuánto tiene que recuperar?" da lo que dice.
* La escena 3D no carga nada de afuera (la CSP de Vercel lo bloquearía) y la
  landing en los tres idiomas la monta y traduce su leyenda.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
DECK = RAIZ / "presentation" / "gerencia" / "deck.html"
DESCARGAS = RAIZ / "landing" / "descargas"
PDF = DESCARGAS / "MVKobraAI_Presentacion_Gerencia.pdf"
PPTX = DESCARGAS / "MVKobraAI_Presentacion_Gerencia.pptx"
HERO3D = RAIZ / "landing" / "hero3d.js"
LANDINGS = {
    "es": RAIZ / "landing" / "index.html",
    "pt": RAIZ / "landing" / "pt" / "index.html",
    "en": RAIZ / "landing" / "en" / "index.html",
}
DIAPOSITIVAS = 14
TOPE_MB = 10


def _deck() -> str:
    return DECK.read_text(encoding="utf-8")


def _sin_comentarios(html: str) -> str:
    return re.sub(r"<!--.*?-->", "", html, flags=re.S)


def test_deck_tiene_14_diapositivas_cada_una_con_notas():
    html = _sin_comentarios(_deck())
    secciones = re.findall(r'<section class="slide[^"]*">(.*?)</section>', html, flags=re.S)
    assert len(secciones) == DIAPOSITIVAS
    for i, cuerpo in enumerate(secciones, 1):
        nota = re.search(r'<aside class="notas">(.*?)</aside>', cuerpo, flags=re.S)
        assert nota and len(nota.group(1).strip()) > 40, f"diapositiva {i} sin notas del orador"


def test_deck_es_honesto_sobre_datos_y_casos():
    texto = _sin_comentarios(_deck())
    assert "datos sintéticos" in texto
    assert "todavía no tenemos casos públicos" in texto
    assert "Ejemplo ilustrativo" in texto
    # Nada de resultados medidos que no tenemos.
    for prohibido in ("casos de éxito", "clientes satisfechos", "ROI garantizado", "aumentó el recupero"):
        assert prohibido.lower() not in texto.lower(), prohibido


@pytest.mark.parametrize(
    "precio",
    ["US$99", "US$690", "US$49/mes", "US$349", "US$1.500", "$U 13.960",
     "300 gestiones", "1.000 gestiones", "US$79/mes", "US$69/mes"],
)
def test_precios_del_deck_coinciden_con_la_landing(precio):
    # Se compara el texto visible: la landing escribe "US$79<small>/mes</small>".
    landing = re.sub(r"<[^>]+>", "", LANDINGS["es"].read_text(encoding="utf-8"))
    deck = re.sub(r"<[^>]+>", "", _sin_comentarios(_deck()))
    sin_espacios = precio.replace(" ", "")
    assert precio in deck or sin_espacios in deck.replace(" ", ""), f"{precio} no está en el deck"
    assert precio in landing or sin_espacios in landing.replace(" ", ""), (
        f"{precio} está en el deck pero no en la landing: ¿cambió el precio?"
    )


def test_cuenta_del_umbral_es_correcta():
    deck = _deck()
    assert "≈ $U 13.960" in deck and "$U 10.000.000" in deck
    umbral = 13_960 / 10_000_000 * 100
    assert f"{umbral:.2f}".replace(".", ",") + " %" in deck


def test_deck_no_carga_nada_de_afuera():
    html = _sin_comentarios(_deck())
    externos = re.findall(r'(?:src|href)="(https?://[^"]+)"', html)
    assert externos == []
    assert 'from "/landing/hero3d.js"' in html


def test_los_cuadros_del_producto_existen():
    html = _sin_comentarios(_deck())
    for src in re.findall(r'<img src="([^"]+)"', html):
        assert (DECK.parent / src).is_file(), src


def test_pdf_descargable_tiene_las_diapositivas_y_pesa_poco():
    # Sin pypdf (no está en requirements.txt): Chromium escribe cada página
    # como un objeto /Type /Page suelto, sin object streams comprimidos.
    assert PDF.is_file()
    assert PDF.stat().st_size < TOPE_MB * 1e6
    crudo = PDF.read_bytes()
    assert b"/ObjStm" not in crudo, "el PDF comprime sus objetos: contar páginas con un parser"
    assert len(re.findall(rb"/Type\s*/Page(?![s\w])", crudo)) == DIAPOSITIVAS
    ancho, alto = map(float, re.search(rb"/MediaBox\s*\[\s*0 0 ([\d.]+) ([\d.]+)", crudo).groups())
    assert abs(ancho / alto - 16 / 9) < 0.01
    # El texto queda seleccionable (no es una imagen por página): lleva fuentes.
    assert b"/FontFile" in crudo


def test_pptx_descargable_tiene_las_diapositivas_con_notas():
    from pptx import Presentation

    assert PPTX.is_file()
    assert PPTX.stat().st_size < TOPE_MB * 1e6
    prs = Presentation(str(PPTX))
    assert len(prs.slides) == DIAPOSITIVAS
    assert abs(prs.slide_width / prs.slide_height - 16 / 9) < 0.01
    for i, diapo in enumerate(prs.slides, 1):
        assert diapo.has_notes_slide and diapo.notes_slide.notes_text_frame.text.strip(), i


@pytest.mark.parametrize("idioma", sorted(LANDINGS))
def test_landing_linkea_la_presentacion_y_monta_el_3d(idioma):
    html = LANDINGS[idioma].read_text(encoding="utf-8")
    for archivo in (PDF, PPTX):
        assert f"/landing/descargas/{archivo.name}" in html
    assert '<canvas id="hero3d"' in html
    assert '<script type="module" src="/landing/hero3d.js"></script>' in html
    if idioma != "es":
        bloque = re.search(r"var I18N=\{(.*?)\n\};", LANDINGS["es"].read_text(encoding="utf-8"), flags=re.S)
        assert bloque, "no encontré el diccionario I18N"
        for clave in ("h3d:", "bandpres:"):
            assert bloque.group(1).count(clave) >= 2, f"falta la traducción {clave}"


def test_escena_3d_es_liviana_y_no_carga_nada_de_afuera():
    js = HERO3D.read_text(encoding="utf-8")
    assert HERO3D.stat().st_size < 30_000
    assert not re.search(r"(?:import|fetch)\s*\(?\s*['\"]https?://", js)
    assert "prefers-reduced-motion" in js
    assert re.search(r"export function montar\(", js)
    assert re.search(r"export function cartera\(", js)
