# © 2026 Martín Viera. Todos los derechos reservados.

"""
MV Kobra AI · IA del vendedor, solo por contrato (cliente del gateway)
====================================================================
La IA la pone cada cliente (decisión del dueño, 10/12/2026): conecta su
propia cuenta —Claude, ChatGPT, Gemini o Grok— y elige el modelo en
Configuración (`kobra/llm.py`). Así el consumo lo paga y lo regula él.

Este módulo es la excepción, APAGADA por defecto: si a un cliente puntual se
le vende la IA puesta por el vendedor, se le emite a mano una licencia con la
feature `apis_incluidas`, y entonces —solo cuando NO cargó clave propia— el
programa le pide el trabajo al backend del vendedor (`backend_venta/app.py`:
`/gateway/llm` y `/gateway/transcribir`). Ningún plan del catálogo la trae.

Orden de preferencia (lo decide quien llama, no este módulo):
  1. la clave propia del cliente, si la cargó — su cuenta, su modelo;
  2. este gateway, si su licencia trae `apis_incluidas` explícitamente;
  3. nada: el llamador degrada a plantillas como siempre.

Qué hace falta para que esté disponible:
  * una licencia activada (`kobra.edicion.CLAVE_TOKEN` en la configuración)
    que traiga `apis_incluidas` en sus features;
  * la URL del gateway: firmada dentro de la licencia (claim `gw`), o
    `KOBRA_GATEWAY_URL` en el entorno, o `GATEWAY_URL` en la configuración.
    Tiene que ser https —la licencia viaja como Bearer—; http solo contra
    localhost, para desarrollo.

Nunca lanza salvo que se pida (`lanzar=True`): devuelve None y el llamador
decide el fallback, igual que `kobra.llm.generar`.
"""
from __future__ import annotations

import base64
import os
from urllib.parse import urlparse

import requests

from kobra import config as kconfig

CLAVE_URL = "GATEWAY_URL"
ENV_URL = "KOBRA_GATEWAY_URL"
FEATURE = "apis_incluidas"
_HOSTS_LOCALES = ("localhost", "127.0.0.1", "::1")
_AUDIO_MAX_BYTES = 25 * 1024 * 1024


def _claims() -> dict:
    try:
        from kobra import plan as kplan
        c = kplan.claims()
    except Exception:
        return {}
    return c if isinstance(c, dict) else {}


def url() -> str | None:
    """La URL base del gateway, validada, o None."""
    crudo = (os.getenv(ENV_URL) or kconfig.leer_extra(CLAVE_URL)
             or _claims().get("gw") or "")
    crudo = str(crudo).strip().rstrip("/")
    if not crudo:
        return None
    p = urlparse(crudo)
    if p.scheme == "https" and p.hostname:
        return crudo
    if p.scheme == "http" and p.hostname in _HOSTS_LOCALES:
        return crudo
    return None


def _token() -> str | None:
    try:
        from kobra.edicion import CLAVE_TOKEN
    except Exception:
        return None
    t = kconfig.leer_extra(CLAVE_TOKEN)
    return t.strip() if isinstance(t, str) and t.strip() else None


def disponible() -> bool:
    """¿Esta licencia trae la IA del vendedor? Chequeo barato y sin red.

    Se exige la feature ESCRITA en la licencia: `kplan.permite` da True
    también cuando no hay plan que aplicar (copia del dueño, repo), y eso no
    puede prender un gasto que paga el vendedor."""
    if not url() or not _token():
        return False
    from kobra import plan as kplan
    feats = _claims().get("features")
    return (isinstance(feats, list) and "apis_incluidas" in feats
            and kplan.permite("apis_incluidas"))


def _post(ruta: str, cuerpo: dict, timeout: int) -> dict:
    r = requests.post(f"{url()}{ruta}", json=cuerpo, timeout=timeout,
                      headers={"Authorization": f"Bearer {_token()}"})
    if not r.ok:
        try:
            detalle = r.json().get("detail")
        except Exception:
            detalle = None
        raise RuntimeError(f"gateway {ruta}: HTTP {r.status_code}"
                           + (f" — {detalle}" if detalle else ""))
    return r.json()


def generar(prompt: str, system: str | None = None, max_tokens: int = 600,
            timeout: int = 60, lanzar: bool = False) -> str | None:
    """Texto generado por la IA incluida, o None si no está disponible o falla."""
    if not disponible():
        if lanzar:
            raise RuntimeError("La IA incluida no está disponible: hace falta una licencia "
                               "Pro/Enterprise activada y la URL del gateway.")
        return None
    cuerpo = {"prompt": prompt, "max_tokens": int(max_tokens)}
    if system:
        cuerpo["system"] = system
    try:
        texto = _post("/gateway/llm", cuerpo, timeout).get("texto")
        return texto.strip() if isinstance(texto, str) else None
    except Exception:
        if lanzar:
            raise
        return None


def transcribir(path: str, idioma: str = "es", timeout: int = 180) -> dict | None:
    """Whisper vía el gateway: {"text", "segments", "duration"} o None.

    Devuelve los segmentos con timestamps siempre (el servidor pide
    `verbose_json`): el que solo quiere el texto toma `["text"]`."""
    if not disponible():
        return None
    try:
        if os.path.getsize(path) > _AUDIO_MAX_BYTES:
            return None
        with open(path, "rb") as f:
            audio = base64.b64encode(f.read()).decode("ascii")
        r = _post("/gateway/transcribir",
                  {"audio_b64": audio, "nombre": os.path.basename(path), "idioma": idioma},
                  timeout)
    except Exception:
        return None
    if not isinstance(r.get("text"), str):
        return None
    return {"text": r["text"], "segments": r.get("segments") or [],
            "duration": r.get("duration")}
