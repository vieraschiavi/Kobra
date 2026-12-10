# © 2026 Martín Viera. Todos los derechos reservados.

"""
MV Kobra AI · IA incluida del plan Pro (cliente del gateway del vendedor)
=======================================================================
El Pro se vende como "APIs de IA incluidas · no traés las tuyas". Hasta este
módulo, el programa del cliente solo sabía usar claves propias
(`kobra/llm.py`, Whisper en `kobra/voz.py` y `kobra/copiloto.py`): un cliente
Pro sin claves tenía un producto sin IA.

Ahora, cuando no hay clave propia, esos tres caminos le piden el trabajo al
backend del vendedor (`backend_venta/app.py`: `/gateway/llm` y
`/gateway/transcribir`), autenticados con la licencia del cliente. El
vendedor pone las claves, elige el modelo y mide el consumo.

Orden de preferencia (lo decide quien llama, no este módulo):
  1. la clave propia del cliente, si la cargó — su cuenta, su modelo;
  2. este gateway, si la licencia incluye `apis_incluidas`;
  3. nada: el llamador degrada a plantillas como siempre.

Qué hace falta para que esté disponible:
  * una licencia activada (`kobra.edicion.CLAVE_TOKEN` en la configuración);
  * que esa licencia traiga la feature `apis_incluidas` (Pro, Enterprise);
  * la URL del gateway. Normalmente viene FIRMADA dentro de la licencia
    (claim `gw`, lo pone el checkout cuando tiene `KOBRA_GATEWAY_URL`): el
    instalador público se arma sin `edicion.json`, así que la licencia que el
    cliente pega es lo único que seguro llega. Se puede pisar con
    `KOBRA_GATEWAY_URL` en el entorno o `GATEWAY_URL` en la configuración.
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
    """¿Se puede usar la IA incluida? Chequeo barato y sin red."""
    if not url() or not _token():
        return False
    from kobra import plan as kplan
    if kplan.permite("apis_incluidas"):
        return True
    # Licencias Pro/Enterprise emitidas antes de que el catálogo trajera
    # `apis_incluidas`: el plan la incluye hoy, el servidor las acepta igual.
    return _plan_la_incluye(_claims().get("plan"))


def _plan_la_incluye(plan) -> bool:
    try:
        from backend_venta import licencias as klicencias
    except Exception:
        return False
    cfg = klicencias.PLANES.get(plan) if isinstance(plan, str) else None
    return bool(cfg) and "apis_incluidas" in cfg["features"]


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
