# © 2026 Martín Viera. Todos los derechos reservados.
"""
MV Kobra AI · Presentación para gerencia (PDF + PowerPoint)
===========================================================

Arma los dos archivos que se bajan desde la web, a partir de
``presentation/gerencia/deck.html``:

    landing/descargas/MVKobraAI_Presentacion_Gerencia.pdf
    landing/descargas/MVKobraAI_Presentacion_Gerencia.pptx

Pasos:
1. Saca de la película de la web (datos sintéticos) los cuadros que usa el
   deck: cartera priorizada, portal de pagos, calidad y cuentas por cobrar.
2. Levanta un servidor local sobre la raíz del repo y renderiza el deck con
   Playwright (``render.js``): una imagen por diapositiva, el PDF y las notas.
3. Arma el PowerPoint: cada diapositiva es la imagen a sangre y lleva sus
   notas del orador. Se ve idéntico al PDF en cualquier PowerPoint, Keynote o
   Google Slides, aunque no tenga las tipografías; el texto para editar está
   en deck.html.

Requisitos: ffmpeg, Node con Playwright (Chromium) y python-pptx.

Uso:
    python3 presentation/gerencia/build_deck.py
"""
from __future__ import annotations

import functools
import http.server
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading

from PIL import Image
from pptx import Presentation
from pptx.util import Emu, Inches

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AQUI = os.path.join(RAIZ, "presentation", "gerencia")
CUADROS = os.path.join(AQUI, "cuadros")
DESCARGAS = os.path.join(RAIZ, "landing", "descargas")
NOMBRE = "MVKobraAI_Presentacion_Gerencia"
PELICULA = os.path.join(RAIZ, "landing", "video", "MVKobraAI_Pelicula_Demo.es.webm")

# Segundo de la película (versión en castellano) en que cada pantalla está
# quieta y completa. Si se regraba la película, revisar estos segundos contra
# landing/video/pelicula.es.vtt: un cuadro tomado a mitad de un scroll sale
# partido.
CUADROS_DE_LA_PELICULA = {
    "cxc": 11,        # Cuentas por cobrar: antigüedad, DSO, efectividad
    "cartera": 27,    # Cartera priorizada por valor esperado
    "portal": 54,     # Portal de pagos del deudor
    "calidad": 79,    # Calidad de gestión
}

CALIDAD_JPG = 86


def sacar_cuadros() -> None:
    os.makedirs(CUADROS, exist_ok=True)
    for nombre, segundo in CUADROS_DE_LA_PELICULA.items():
        destino = os.path.join(CUADROS, f"{nombre}.jpg")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-ss", str(segundo), "-i", PELICULA,
             "-frames:v", "1", "-q:v", "2", destino],
            check=True,
        )


class _Silencioso(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_args) -> None:  # el render no necesita el log de accesos
        return


def servir_repo() -> tuple[http.server.ThreadingHTTPServer, int]:
    manejador = functools.partial(_Silencioso, directory=RAIZ)
    servidor = http.server.ThreadingHTTPServer(("127.0.0.1", 0), manejador)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    return servidor, servidor.server_address[1]


def renderizar(carpeta: str) -> list[str]:
    servidor, puerto = servir_repo()
    try:
        url = f"http://127.0.0.1:{puerto}/presentation/gerencia/deck.html"
        subprocess.run(["node", os.path.join(AQUI, "render.js"), url, carpeta], check=True)
    finally:
        servidor.shutdown()
    with open(os.path.join(carpeta, "notas.json"), encoding="utf-8") as f:
        return json.load(f)


def armar_pptx(carpeta: str, notas: list[str], destino: str) -> int:
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    vacia = prs.slide_layouts[6]
    imagenes = sorted(f for f in os.listdir(carpeta) if f.startswith("slide_") and f.endswith(".png"))
    if len(imagenes) != len(notas):
        raise RuntimeError(f"{len(imagenes)} imágenes y {len(notas)} notas: no coinciden")
    for archivo, nota in zip(imagenes, notas):
        # JPG para el PowerPoint: en PNG cada diapositiva pesa 1-2 MB y el
        # archivo pasaba de los 20 MB para bajarlo desde la web.
        jpg = os.path.join(carpeta, archivo.replace(".png", ".jpg"))
        Image.open(os.path.join(carpeta, archivo)).convert("RGB").save(jpg, quality=CALIDAD_JPG, optimize=True)
        diapo = prs.slides.add_slide(vacia)
        diapo.shapes.add_picture(jpg, Emu(0), Emu(0), width=prs.slide_width, height=prs.slide_height)
        diapo.notes_slide.notes_text_frame.text = nota
    prs.save(destino)
    return len(imagenes)


def main() -> int:
    sacar_cuadros()
    os.makedirs(DESCARGAS, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        notas = renderizar(tmp)
        pdf = os.path.join(DESCARGAS, f"{NOMBRE}.pdf")
        shutil.copyfile(os.path.join(tmp, "deck.pdf"), pdf)
        pptx = os.path.join(DESCARGAS, f"{NOMBRE}.pptx")
        n = armar_pptx(tmp, notas, pptx)
    for ruta in (pdf, pptx):
        print(f"[OK] {os.path.relpath(ruta, RAIZ)}  {os.path.getsize(ruta) / 1e6:.1f} MB")
    print(f"[OK] {n} diapositivas, cada una con sus notas del orador")
    return 0


if __name__ == "__main__":
    sys.exit(main())
