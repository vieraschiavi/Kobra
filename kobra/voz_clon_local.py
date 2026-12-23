# © 2026 Martín Viera. Todos los derechos reservados.

"""
MV Kobra AI · Clonado de voz LOCAL y gratuito
==============================================
Alternativa sin costo a `kobra/voz_tts.py` (ElevenLabs, que cobra por carácter):
sintetiza texto imitando una voz de referencia, corriendo el modelo en la
propia máquina. Cero costo por uso y los datos nunca salen del equipo — que
para un producto que vende cumplimiento no es un detalle menor.

Se apoya en modelos open source de clonado *zero-shot*: alcanza un clip corto
de la voz a imitar, sin entrenar nada. Se prueban en orden de calidad y se usa
el primero disponible:

  1. Chatterbox (Resemble AI, MIT) — multilingüe, buena prosodia.
  2. XTTS-v2 (Coqui) — clásico, soporta español, más pesado.

Ambos corren en CPU (lento pero suficiente: la demo son 9 frases que se
generan UNA vez en build time) y aprovechan GPU si la hay.

Este módulo es la misma interfaz que `voz_tts.sintetizar`, así que el
generador del chatvoice puede usar cualquiera de los dos motores sin cambios.

Instalación (solo hace falta en la máquina que arma el paquete):
    pip install chatterbox-tts        # opción 1
    pip install TTS                   # opción 2 (XTTS-v2)
"""
from __future__ import annotations

import io
import os

# Muestra de voz de referencia por defecto: la locución del video oficial.
# Centinela: pedir explícitamente la voz propia del modelo, sin clonar.
SIN_CLONAR = "__sin_clonar__"

REFERENCIA_DEFAULT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "assets", "video", "MVKobraAI_Copiloto_Demo.mp4")

_MOTOR = None      # cache del modelo cargado (cargarlo cuesta segundos)
_MOTOR_NOMBRE = None


def motor_disponible() -> str:
    """Devuelve el nombre del motor de clonado instalado ('chatterbox',
    'xtts') o '' si no hay ninguno. No carga el modelo: solo comprueba el
    import, para poder decidir barato si vale la pena seguir."""
    import importlib.util
    if importlib.util.find_spec("chatterbox") is not None:
        return "chatterbox"
    if importlib.util.find_spec("TTS") is not None:
        return "xtts"
    return ""


def _referencia_wav(referencia: str | None) -> str | None:
    """Normaliza la muestra de referencia a un WAV mono 24 kHz en un temporal.
    Acepta un MP4/MP3/WAV — si viene un video, extrae el audio.

    `referencia=SIN_CLONAR` devuelve None: el modelo usa su propia voz. Sirve
    para que el CLIENTE de la demo no suene igual que el gestor — si los dos
    salen de la misma muestra clonada, la llamada parece una persona hablando
    sola y se pierde la ilusión de conversación."""
    import shutil
    import subprocess
    import tempfile
    if referencia is SIN_CLONAR:
        return None
    ref = referencia or REFERENCIA_DEFAULT
    if not os.path.exists(ref):
        raise FileNotFoundError(f"No encuentro la muestra de voz: {ref}")
    # Una muestra que ya es WAV (la que graba la pantalla de voz clonada) el
    # modelo la lee directo y la remuestrea él. Sin esto, clonar gratis exigía
    # ffmpeg, que es una dependencia de SISTEMA que el instalador no trae.
    if ref.lower().endswith(".wav") and shutil.which("ffmpeg") is None:
        return ref
    destino = os.path.join(tempfile.mkdtemp(), "referencia.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", ref,
                    "-vn", "-ac", "1", "-ar", "24000", destino], check=True)
    return destino


def referencia_grave(origen: str | None = None, factor: float = 0.72) -> str:
    """Deriva una muestra de voz MASCULINA a partir de otra, bajándole el tono.

    La locución del video oficial es de mujer, y en el guion de la demo el
    cliente es "Juan Pérez". Clonar la misma muestra para los dos roles deja
    una llamada donde gestor y cliente son la misma persona y encima el varón
    suena a mujer — que es exactamente lo que se reportó.

    `asetrate` baja tono *y* formantes a la vez (equivale a un tracto vocal más
    largo, que es lo que distingue una voz masculina de una femenina) y
    `atempo` devuelve la duración original. Con factor 0.72 la referencia pasa
    de ~186 Hz a ~134 Hz: rango masculino (hombre 85-165 Hz, mujer 165-255 Hz).

    OJO: `asetrate` es relativo al sample rate de ENTRADA, no a un valor fijo.
    El material de origen está a 44,1 kHz, así que hay que remuestrear a 24 kHz
    ANTES de aplicarlo — si no, el factor efectivo es (24000·f)/44100 y la voz
    se va muchísimo más grave de lo pedido (con f=0.74 daba 0.40: 77 Hz, una
    voz de bajo antinatural que además desestabilizaba al clonador).

    Devuelve la ruta del WAV derivado (cacheado por factor: convertir cuesta).
    """
    import subprocess
    import tempfile
    src = origen if (origen and origen is not SIN_CLONAR) else REFERENCIA_DEFAULT
    if not os.path.exists(src):
        raise FileNotFoundError(f"No encuentro la muestra de voz: {src}")
    marca = os.path.splitext(os.path.basename(src))[0][:40]
    destino = os.path.join(tempfile.gettempdir(),
                           f"kobra_ref_grave_{marca}_{int(factor * 100)}.wav")
    if os.path.exists(destino):
        return destino
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af",
         f"aresample=24000,asetrate=24000*{factor},"
         f"aresample=24000,atempo={1 / factor:.6f}",
         "-vn", "-ac", "1", "-ar", "24000", destino], check=True)
    return destino


def _cargar(nombre: str):
    """Carga el modelo (caro: segundos) y lo cachea.

    Para Chatterbox se usa SIEMPRE el modelo MULTILINGÜE, no el base: el base
    es de inglés y, al darle texto en español, lo pronuncia con fonética
    inglesa — suena raro y pierde el acento. El multilingüe recibe el
    `language_id` y respeta la pronunciación del idioma."""
    global _MOTOR, _MOTOR_NOMBRE
    if _MOTOR is not None and _MOTOR_NOMBRE == nombre:
        return _MOTOR
    if nombre == "chatterbox":
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        _MOTOR = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    else:
        from TTS.api import TTS as CoquiTTS
        _MOTOR = CoquiTTS("tts_models/multilingual/multi-dataset/xtts_v2")
    _MOTOR_NOMBRE = nombre
    return _MOTOR


def _partir_en_frases(texto: str, max_chars: int = 90) -> list[str]:
    """Parte el texto en frases de a lo sumo `max_chars`.

    Dos motivos: (1) el modelo se degrada con entradas largas — pierde prosodia
    y a veces se traba repitiendo; (2) el pico de memoria crece con el largo, y
    una frase larga puede tumbar el proceso entero en una máquina sin GPU.
    Se corta por fin de oración, y si una oración sigue siendo enorme, por coma.
    """
    import re
    frases, actual = [], ""
    for parte in re.split(r"(?<=[.!?…])\s+", (texto or "").strip()):
        if not parte:
            continue
        if len(actual) + len(parte) + 1 <= max_chars:
            actual = f"{actual} {parte}".strip()
            continue
        if actual:
            frases.append(actual)
        if len(parte) <= max_chars:
            actual = parte
            continue
        # Oración sola más larga que el tope: cortar por comas.
        actual = ""
        for trozo in re.split(r"(?<=,)\s+", parte):
            if len(actual) + len(trozo) + 1 <= max_chars:
                actual = f"{actual} {trozo}".strip()
            else:
                if actual:
                    frases.append(actual)
                actual = trozo
    if actual:
        frases.append(actual)
    return frases or [texto]


def _toma_creible(muestras: int, sr: int, texto: str) -> bool:
    """¿La duración del audio se corresponde con el texto que se pidió?

    El modelo a veces se traba repitiendo: 'Sí, confirmo.' (13 caracteres)
    salió una vez como 4,4 segundos de audio. El síntoma es siempre el mismo —
    dura mucho más de lo que el texto justifica. El castellano hablado va a
    ~14 caracteres por segundo; se deja el doble de margen más 1,5 s de colchón
    para frases muy cortas, así que solo se descartan tomas claramente rotas.

    El defecto contrario también pasa: el modelo corta antes de tiempo
    ("forcing EOS") y se come el final de la frase. Una frase de más de 40
    caracteres que dura menos del 60% de lo esperable a 14 car/s es una toma
    cortada (hablar a más de ~23 car/s no lo hace nadie).
    """
    if not sr:
        return True
    segundos = muestras / float(sr)
    if len(texto) >= 40 and segundos < len(texto) / 14.0 * 0.6:
        return False
    return segundos <= len(texto) / 14.0 * 2.0 + 1.5


def sintetizar(texto: str, voice_id: str | None = None, api_key: str | None = None,
               modelo: str | None = None, referencia: str | None = None,
               idioma: str = "es", formato: str = "mp3",
               exaggeration: float = 0.4, cfg_weight: float = 0.6,
               max_chars: int = 90, semilla: int | None = None) -> dict:
    """Sintetiza `texto` clonando la voz de `referencia`.

    Misma firma y mismo dict de retorno que `voz_tts.sintetizar`, para que sea
    intercambiable: {"ok", "audio" (bytes MP3), "caracteres", "costo_est_usd",
    "error"}. `voice_id`/`api_key`/`modelo` se aceptan y se ignoran — existen
    solo para que el llamador no tenga que saber qué motor está usando.
    El costo siempre es 0: corre local.

    `formato="wav"` devuelve WAV sin pasar por ffmpeg: es lo que usa la
    pantalla para escuchar la voz, y el navegador lo reproduce igual.

    `exaggeration`/`cfg_weight` dan el estilo: los valores por defecto son
    los de una llamada de cobranza (sobria). Una locución de video pide algo
    más de expresión y un `cfg_weight` más bajo, que deja hablar a un ritmo
    natural en vez de pausado. `max_chars` decide cuánto texto va por toma:
    una frase de subtítulo entera suena mejor de corrido que partida en dos.
    `semilla` fija el azar del modelo: la misma frase da el mismo audio.

    Nunca levanta excepción: ante cualquier fallo devuelve ok=False con el
    motivo, para no cortar un build por un problema de audio.
    """
    caracteres = len(texto or "")
    vacio = {"ok": False, "audio": None, "caracteres": caracteres,
             "costo_est_usd": 0.0}
    if not texto:
        return {**vacio, "error": "Falta el texto a sintetizar."}
    nombre = motor_disponible()
    if not nombre:
        return {**vacio, "error": "No hay motor de clonado local instalado "
                                  "(pip install chatterbox-tts)."}
    try:
        import numpy as np
        import soundfile as sf
        ref = _referencia_wav(referencia)
        motor = _cargar(nombre)

        # Se sintetiza frase por frase y se concatena: entradas cortas dan
        # mejor prosodia y evitan el pico de memoria que puede tumbar el
        # proceso en una máquina sin GPU.
        trozos, sr = [], 24000
        for frase in _partir_en_frases(texto, max_chars=max_chars):
            # Si la toma sale trabada (el modelo repitiendo), se reintenta:
            # es no determinístico, así que otra pasada suele salir limpia.
            # Se queda con la última si ninguna convence — audio imperfecto es
            # mejor que ningún audio, y el turno igual queda utilizable.
            for _intento in range(3):
                if semilla is not None:
                    import torch
                    torch.manual_seed(semilla + _intento)
                if nombre == "chatterbox":
                    # exaggeration bajo y cfg_weight algo alto = lectura sobria,
                    # sin sobreactuar: es una llamada de cobranza, no un audiolibro.
                    wav = motor.generate(frase, language_id=idioma,
                                         **({"audio_prompt_path": ref} if ref else {}),
                                         exaggeration=exaggeration, cfg_weight=cfg_weight,
                                         temperature=0.7)
                    trozo = wav.squeeze(0).cpu().numpy() if hasattr(wav, "cpu") else np.asarray(wav)
                    sr = motor.sr
                else:
                    trozo = np.asarray(motor.tts(text=frase, speaker_wav=ref, language=idioma)
                                       if ref else motor.tts(text=frase, language=idioma))
                if _toma_creible(len(np.ravel(trozo)), sr, frase):
                    break
            trozos.append(np.asarray(trozo, dtype=np.float32))
            # Respiro corto entre frases: sin esto se atropellan al unirlas.
            trozos.append(np.zeros(int(sr * 0.18), dtype=np.float32))
        audio = np.concatenate(trozos[:-1]) if len(trozos) > 1 else trozos[0]

        buf = io.BytesIO()
        sf.write(buf, audio, sr, format="WAV")
        if formato == "wav":
            return {"ok": True, "audio": buf.getvalue(), "caracteres": caracteres,
                    "costo_est_usd": 0.0, "error": None}
        # A MP3 (lo que consume el dashboard estático), vía ffmpeg por stdin.
        import subprocess
        mp3 = subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "wav", "-i", "pipe:0",
             "-codec:a", "libmp3lame", "-q:a", "3", "-f", "mp3", "pipe:1"],
            input=buf.getvalue(), capture_output=True, check=True).stdout
        return {"ok": True, "audio": mp3, "caracteres": caracteres,
                "costo_est_usd": 0.0, "error": None}
    except Exception as e:
        return {**vacio, "error": f"{type(e).__name__}: {str(e)[:250]}"}
