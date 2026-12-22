# © 2026 Martín Viera. Todos los derechos reservados.

"""
MV Kobra AI · Backend de venta — FastAPI (Edición Venta)
=====================================================
Implementación real de `docs/BACKEND_VENTA.md` (que hasta ahora era solo
diseño/esbozo): licencias JWT, gateway de APIs medido y webhook de pago +
descarga. Corre local para desarrollo/pruebas:

    uvicorn backend_venta.app:app --reload --port 8100

Lo que **falta para producción** (a propósito, no es código que se pueda
inventar):
  - Desplegarlo en un servidor real (Render/Fly/EC2/lo que uses).
  - Conectar el webhook de MercadoPago a la URL pública de este servicio.
  - Cargar `ANTHROPIC_API_KEY` / `MP_ACCESS_TOKEN` reales como secretos del
    servidor (nunca en el repo).
  - Publicar el instalador real en `KOBRA_INSTALADOR_PATH` (o adaptar
    `/descargar/{token}` a S3/Blob storage si se prefiere).
  - Cargar `OPENAI_API_KEY` para `/gateway/transcribir` (Whisper del Pro).
  - `/gateway/llm` y `/gateway/transcribir` (IA pagada por el vendedor) están
    APAGADOS para todos los planes: la IA la pone cada cliente. Solo responden
    a una licencia emitida a mano con la feature `apis_incluidas`. Si se usa:
    el programa del cliente los usa solo (kobra/gateway.py) cuando no cargó
    claves propias. Cargá `KOBRA_GATEWAY_URL` (la URL pública de este
    servicio, https) en el entorno del checkout (Vercel): viaja firmada dentro
    de cada licencia Pro/Enterprise y el programa la lee de ahí.
  - `/gateway/tts`, `/gateway/twilio` y `/gateway/whatsapp` quedan como
    endpoints con el circuito de licencia+cupo+medición ya armado, pero SIN
    proveedor real conectado todavía (devuelven 501) — conectar Twilio/TTS/
    WhatsApp reales es trabajo de integración específico, no algo que
    convenga fabricar sin poder probarlo contra la cuenta real del cliente.
"""
from __future__ import annotations

import os
import re
import secrets
from datetime import datetime, timedelta, timezone

import requests
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse

from backend_venta import descargas, licencias, uso
from kobra import auditoria as kauditoria
from kobra import config as kconfig
from kobra import limitador as klimite

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = FastAPI(title="MV Kobra AI · Backend de venta", version="1.0.0")
# Red de seguridad general: `requerir_licencia`/`requerir_admin` no tenían
# ningún freno de intentos —a diferencia del login de webapp/backend/api.py—,
# así que se podía tantear el token Bearer sin límite. Esto cubre eso y todo
# el resto (webhook de MercadoPago, gateways medidos) de una sola vez.
app.add_middleware(klimite.LimitadorGeneral)


# ---------------------------------------------------------------------------
# Autenticación de licencia (clientes finales) y de admin (vos)
# ---------------------------------------------------------------------------
def requerir_licencia(authorization: str = Header(...)) -> dict:
    token = authorization.removeprefix("Bearer ").strip()
    r = licencias.licencia_activa(token)
    if not r["ok"]:
        raise HTTPException(401, r["error"])
    return r["claims"]


def _admin_token() -> str:
    t = os.environ.get("KOBRA_BACKEND_ADMIN_TOKEN") or kconfig.leer_extra("BACKEND_ADMIN_TOKEN")
    if not t:
        t = secrets.token_hex(24)
        kconfig.guardar_extra("BACKEND_ADMIN_TOKEN", t)
        print(f"[backend_venta] Token de admin generado (guardalo, no se vuelve a mostrar): {t}")
    return t


def requerir_admin(authorization: str = Header(...)) -> None:
    recibido = authorization.removeprefix("Bearer ").strip()
    if not secrets.compare_digest(recibido, _admin_token()):
        raise HTTPException(403, "no autorizado")


def _chequear_cupo(claims: dict) -> None:
    cupo = claims.get("cupo_mensual")
    if cupo is None:
        return  # enterprise / sin tope
    usados = uso.gestiones_mes(claims["sub"])
    if usados >= cupo and not licencias.plan_permite_excedente(claims.get("plan", "")):
        raise HTTPException(402, "Cupo mensual agotado para este plan.")


# ---------------------------------------------------------------------------
# 1) Licencias
# ---------------------------------------------------------------------------
@app.post("/licencias/emitir")
async def emitir(payload: dict, _admin: None = Depends(requerir_admin)):
    """Emisión manual (PoC, venta directa, soporte) — no pasa por MercadoPago."""
    cliente_id = str(payload.get("cliente_id") or "").strip()
    plan = str(payload.get("plan") or "starter")
    if not cliente_id:
        raise HTTPException(400, "falta 'cliente_id'")
    if plan not in licencias.PLANES:
        raise HTTPException(400, f"plan inválido: {plan!r}")
    lic = licencias.emitir_licencia(cliente_id, plan)
    kauditoria.registrar("licencia_emitida_manual", {"cliente": cliente_id, "plan": plan})
    return {"licencia": lic, "plan": plan}


@app.get("/licencias/estado")
async def estado(claims: dict = Depends(requerir_licencia)):
    u = uso.uso_mes(claims["sub"])
    return {
        "cliente": claims["sub"], "plan": claims["plan"], "edicion": claims.get("edition"),
        "cupo_mensual": claims.get("cupo_mensual"), "usado_este_mes": u["gestiones"],
        "features": claims.get("features", []), "expira": claims["exp"],
    }


# ---------------------------------------------------------------------------
# 2) Gateway de APIs (medido)
# ---------------------------------------------------------------------------
_PROMPT_COPILOTO = (
    "Sos un copiloto experto en cobranzas para un gestor humano. Analizá la "
    "siguiente conversación con un deudor y devolvé ÚNICAMENTE un objeto JSON "
    "válido (sin texto alrededor, sin markdown) con estas claves:\n"
    '{"sentimiento":"Positivo|Neutro|Negativo","temperatura":<0-100, disposición '
    'del cliente a pagar>,"tecnicas":[<técnicas de negociación, 2 a 4 strings '
    'cortos>],"proxima_jugada":"<qué debería hacer el gestor ahora, 1 frase>",'
    '"guion":"<exactamente qué decir ahora, 1-2 frases, tono profesional, '
    'español neutro, SIN modismos>"}\n\n'
    "Respetá la ley (no amenazar, no hostigar). Conversación:\n\"\"\"\n{texto}\n\"\"\""
)


@app.post("/gateway/claude")
async def gateway_claude(payload: dict, claims: dict = Depends(requerir_licencia)):
    if "copiloto" not in claims.get("features", []):
        raise HTTPException(403, "el plan no incluye el Copiloto IA")

    texto = str(payload.get("texto", ""))[:4000].strip()
    if not texto:
        raise HTTPException(400, "falta 'texto'")

    key = os.environ.get("ANTHROPIC_API_KEY") or kconfig.leer_extra("ANTHROPIC_API_KEY")
    if not key:
        raise HTTPException(503, "ANTHROPIC_API_KEY no configurada en el servidor del gateway")

    # Chequear cupo + llamar al proveedor + registrar el uso, bajo un lock
    # por cliente: sin esto, dos pedidos concurrentes del mismo cliente
    # pueden pasar el chequeo de cupo antes de que ninguno registre uso
    # (ver docstring de uso.lock_cliente).
    with uso.lock_cliente(claims["sub"]):
        _chequear_cupo(claims)
        try:
            r = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
                json={"model": "claude-haiku-4-5", "max_tokens": 500,
                      "messages": [{"role": "user", "content": _PROMPT_COPILOTO.format(texto=texto)}]},
                timeout=30,
            )
            data = r.json()
            if not r.ok:
                raise HTTPException(502, (data.get("error") or {}).get("message", "error de Anthropic"))
            usage = data.get("usage", {})
            uso.registrar_uso(claims["sub"], canal="claude", gestion_id=payload.get("gestion_id"),
                              tok_in=usage.get("input_tokens", 0), tok_out=usage.get("output_tokens", 0))
            texto_resp = (data.get("content") or [{}])[0].get("text", "")
            return {"ok": True, "raw": texto_resp}
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(500, f"error llamando a Claude: {e}") from e


# ---------------------------------------------------------------------------
# 2b) IA incluida del plan Pro: texto (LLM) y transcripción (Whisper)
#
# El Pro se vende como "APIs de IA incluidas · no traés las tuyas". Hasta acá
# eso no existía: el programa del cliente solo sabía usar claves propias, y el
# único endpoint del gateway (`/gateway/claude`) servía un prompt fijo del
# copiloto. Estos dos son genéricos —los mismos que usa `kobra/llm.py` y el
# Whisper de `kobra/voz.py`/`kobra/copiloto.py`— y los llama
# `kobra/gateway.py` cuando el cliente no cargó su propia clave.
#
# Tres frenos, porque la clave del proveedor es del VENDEDOR y la paga él:
#   1. feature `apis_incluidas` en la licencia. NINGÚN plan la trae (la IA
#      la pone cada cliente, decisión del dueño 10/12/2026): solo una
#      licencia emitida a mano para un contrato puntual prende esto;
#   2. presupuesto mensual por licencia (tokens y minutos de audio), con
#      techo configurable por variable de entorno;
#   3. ritmo por licencia (no por IP: una licencia robada desde 50 IPs
#      sigue siendo una sola licencia).
# El modelo lo elige el servidor, nunca el cliente: si lo eligiera el
# cliente, un Pro de US$349 podría pedir el modelo más caro del catálogo.
#
# Handlers `def` (no `async def`) a propósito: `requests` es bloqueante y una
# transcripción tarda hasta 3 minutos; FastAPI corre los `def` en su pool de
# threads, así que no congelan el webhook de pagos ni a los demás clientes.
# Y el lock por cliente NO se toma alrededor de la llamada al proveedor (con
# 180 s adentro, el segundo pedido de la misma licencia moría a los 10 s con
# un 500): el presupuesto se controla antes y se registra después. Pedidos
# concurrentes pueden pasarse un poco del tope; el ritmo por licencia acota
# cuánto.
#
# Topes de largo generosos: con clave propia, una llamada de 20 minutos o el
# esquema de una base mediana funcionan; el gateway no puede ser peor. Lo que
# cuida el costo es el presupuesto de tokens, no el largo de un pedido.
# ---------------------------------------------------------------------------
_LLM_MAX_PROMPT = 120_000
_LLM_MAX_SYSTEM = 60_000
_LLM_MAX_TOKENS = 1500
_AUDIO_MAX_BYTES = 25 * 1024 * 1024          # límite de la API de Whisper
_COSTO_TOK_IN_USD = 1.0 / 1_000_000          # referencia (modelo chico); estimación
_COSTO_TOK_OUT_USD = 5.0 / 1_000_000
_COSTO_MIN_AUDIO_USD = 0.006
_ritmo_ia = klimite.Limitador(permitidos=30, ventana_seg=60)


def _entero_env(nombre: str, defecto: int) -> int:
    try:
        return max(int(os.environ.get(nombre, defecto)), 0)
    except ValueError:
        return defecto


def _exigir_ia_incluida(claims: dict) -> None:
    if "apis_incluidas" not in claims.get("features", []):
        raise HTTPException(403, "esta licencia no incluye IA del vendedor: conectá tu propia "
                                 "cuenta de IA en Configuración")
    try:
        _ritmo_ia.intentar(str(claims.get("sub")))
    except klimite.LimiteIntentos as e:
        raise HTTPException(429, f"demasiados pedidos de IA; reintentar en {e.espera_seg} s") from e


@app.post("/gateway/llm")
def gateway_llm(payload: dict, claims: dict = Depends(requerir_licencia)):
    _exigir_ia_incluida(claims)
    prompt = payload.get("prompt")
    system = payload.get("system")
    if not isinstance(prompt, str) or not prompt.strip():
        raise HTTPException(400, "falta 'prompt'")
    if system is not None and not isinstance(system, str):
        raise HTTPException(400, "'system' tiene que ser texto")
    if len(prompt) > _LLM_MAX_PROMPT or len(system or "") > _LLM_MAX_SYSTEM:
        raise HTTPException(413, "prompt o system demasiado largos")
    try:
        max_tokens = int(payload.get("max_tokens") or 600)
    except (TypeError, ValueError):
        raise HTTPException(400, "'max_tokens' tiene que ser un número") from None
    max_tokens = min(max(max_tokens, 1), _LLM_MAX_TOKENS)

    key = os.environ.get("ANTHROPIC_API_KEY") or kconfig.leer_extra("ANTHROPIC_API_KEY")
    if not key:
        raise HTTPException(503, "ANTHROPIC_API_KEY no configurada en el servidor del gateway")
    modelo = os.environ.get("KOBRA_GATEWAY_MODELO") or "claude-haiku-4-5"
    tope = _entero_env("KOBRA_GATEWAY_TOKENS_MES", 3_000_000)

    if uso.consumo_ia_mes(claims["sub"])["tokens"] >= tope:
        raise HTTPException(429, "se usó todo el presupuesto mensual de IA incluida de esta licencia")
    cuerpo = {"model": modelo, "max_tokens": max_tokens,
              "messages": [{"role": "user", "content": prompt}]}
    if system:
        cuerpo["system"] = system
    try:
        r = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={"x-api-key": key, "anthropic-version": "2023-06-01",
                     "content-type": "application/json"},
            json=cuerpo, timeout=60)
        data = r.json()
    except Exception as e:
        raise HTTPException(502, f"no se pudo llamar al proveedor de IA: {type(e).__name__}") from e
    if not r.ok:
        raise HTTPException(502, (data.get("error") or {}).get("message", "error del proveedor de IA"))
    usage = data.get("usage") or {}
    tin, tout = int(usage.get("input_tokens", 0)), int(usage.get("output_tokens", 0))
    uso.registrar_uso(claims["sub"], canal="llm", tok_in=tin, tok_out=tout,
                      costo_est=tin * _COSTO_TOK_IN_USD + tout * _COSTO_TOK_OUT_USD)
    bloques = [b.get("text", "") for b in (data.get("content") or []) if b.get("type") == "text"]
    return {"ok": True, "texto": "".join(bloques).strip()}


@app.post("/gateway/transcribir")
def gateway_transcribir(payload: dict, claims: dict = Depends(requerir_licencia)):
    import base64
    import binascii
    import re as _re

    _exigir_ia_incluida(claims)
    idioma = str(payload.get("idioma") or "es").lower()
    if not _re.fullmatch(r"[a-z]{2}", idioma):
        raise HTTPException(400, "'idioma' tiene que ser un código de 2 letras")
    nombre = _re.sub(r"[^A-Za-z0-9._-]", "_", str(payload.get("nombre") or "audio.wav"))[-80:]
    crudo = payload.get("audio_b64")
    if not isinstance(crudo, str) or not crudo:
        raise HTTPException(400, "falta 'audio_b64'")
    if len(crudo) > (_AUDIO_MAX_BYTES * 4) // 3 + 8:
        raise HTTPException(413, "audio demasiado grande (máx. 25 MB)")
    try:
        audio = base64.b64decode(crudo, validate=True)
    except (binascii.Error, ValueError):
        raise HTTPException(400, "'audio_b64' no es base64 válido") from None
    if not audio or len(audio) > _AUDIO_MAX_BYTES:
        raise HTTPException(413, "audio vacío o demasiado grande (máx. 25 MB)")

    key = os.environ.get("OPENAI_API_KEY") or kconfig.leer_extra("OPENAI_API_KEY")
    if not key:
        raise HTTPException(503, "OPENAI_API_KEY no configurada en el servidor del gateway")
    tope_min = _entero_env("KOBRA_GATEWAY_MIN_AUDIO_MES", 1500)

    # El tope se mira antes de llamar y el archivo se mide en bytes, no en
    # duración: el último audio del mes puede pasarse del tope. Acotado a un
    # archivo (25 MB) por licencia y por mes.
    if uso.consumo_ia_mes(claims["sub"])["minutos_audio"] >= tope_min:
        raise HTTPException(429, "se usaron todos los minutos de transcripción incluidos este mes")
    try:
        r = requests.post(
            "https://api.openai.com/v1/audio/transcriptions",
            headers={"Authorization": f"Bearer {key}"},
            files={"file": (nombre, audio)},
            data={"model": "whisper-1", "language": idioma,
                  "response_format": "verbose_json",
                  "timestamp_granularities[]": "segment"},
            timeout=180)
        data = r.json()
    except Exception as e:
        raise HTTPException(502, f"no se pudo llamar a Whisper: {type(e).__name__}") from e
    if not r.ok:
        raise HTTPException(502, (data.get("error") or {}).get("message", "error de Whisper"))
    segundos = float(data.get("duration") or 0)
    uso.registrar_uso(claims["sub"], canal="whisper", unidades=segundos,
                      costo_est=segundos / 60.0 * _COSTO_MIN_AUDIO_USD)
    return {"ok": True, "text": data.get("text", ""),
            "segments": data.get("segments") or [], "duration": segundos}


@app.post("/gateway/tts")
async def gateway_tts(payload: dict, claims: dict = Depends(requerir_licencia)):
    """
    Voz premium (ElevenLabs) medida por carácter — a diferencia de la voz
    básica (Twilio/Polly, incluida en "voz"), esta SÍ tiene costo real por
    uso. Por eso exige la feature "voz_premium" aparte: se habilita
    explícitamente por cliente (`emitir_licencia(..., features=[...])`),
    no viene incluida por default en ningún plan — así el precio del plan
    no termina subsidiando un costo variable que no cotizó.
    """
    if "voz_premium" not in claims.get("features", []):
        raise HTTPException(403, "el plan no incluye voz premium (ElevenLabs)")

    texto = str(payload.get("texto", ""))[:2000].strip()
    voice_id = str(payload.get("voice_id", "")).strip()
    if not texto or not voice_id:
        raise HTTPException(400, "faltan 'texto' o 'voice_id'")

    key = os.environ.get("ELEVENLABS_API_KEY") or kconfig.leer_extra("ELEVENLABS_API_KEY")
    if not key:
        raise HTTPException(503, "ELEVENLABS_API_KEY no configurada en el servidor del gateway")

    import base64

    from kobra import voz_tts

    with uso.lock_cliente(claims["sub"]):
        _chequear_cupo(claims)
        r = voz_tts.sintetizar(texto, voice_id, api_key=key)
        if not r["ok"]:
            raise HTTPException(502, f"error llamando a ElevenLabs: {r['error']}")
        uso.registrar_uso(claims["sub"], canal="tts_elevenlabs", gestion_id=payload.get("gestion_id"),
                          unidades=r["caracteres"], costo_est=r["costo_est_usd"])
        return {"ok": True, "audio_b64": base64.b64encode(r["audio"]).decode("ascii"),
                "caracteres": r["caracteres"], "costo_est_usd": r["costo_est_usd"]}


@app.post("/gateway/twilio")
async def gateway_twilio(payload: dict, claims: dict = Depends(requerir_licencia)):
    if "voz" not in claims.get("features", []):
        raise HTTPException(403, "el plan no incluye llamadas de voz")
    _chequear_cupo(claims)
    raise HTTPException(501, "Gateway de Twilio: circuito de licencia/cupo listo, falta conectar "
                             "las credenciales reales del cliente o las tuyas de reventa — ver "
                             "realtime/server.py para la lógica de llamada ya probada.")


@app.post("/gateway/whatsapp")
async def gateway_whatsapp(payload: dict, claims: dict = Depends(requerir_licencia)):
    if "whatsapp" not in claims.get("features", []):
        raise HTTPException(403, "el plan no incluye WhatsApp")
    _chequear_cupo(claims)
    raise HTTPException(501, "Gateway de WhatsApp: circuito de licencia/cupo listo, falta conectar "
                             "la API de WhatsApp Business real — ver docstring del módulo.")


# ---------------------------------------------------------------------------
# 3) Webhook de pago (MercadoPago) + descarga post-pago
# ---------------------------------------------------------------------------
_ESQUEMA_PAGOS = """
CREATE TABLE IF NOT EXISTS pagos_procesados (
    payment_id TEXT PRIMARY KEY,
    procesado  TEXT NOT NULL
)
"""


def _conn_pagos():
    import sqlite3

    from backend_venta.uso import DB_PATH
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute(_ESQUEMA_PAGOS)
    return conn


def _ya_procesado(payment_id) -> bool:
    conn = _conn_pagos()
    try:
        fila = conn.execute("SELECT 1 FROM pagos_procesados WHERE payment_id = ?",
                            (str(payment_id),)).fetchone()
        return fila is not None
    finally:
        conn.close()


def _marcar_procesado(payment_id) -> None:
    from datetime import datetime, timezone
    conn = _conn_pagos()
    try:
        # `OR IGNORE`: si dos avisos del mismo pago entran a la vez, el segundo
        # no explota con UNIQUE — simplemente no agrega nada.
        conn.execute("INSERT OR IGNORE INTO pagos_procesados (payment_id, procesado) VALUES (?,?)",
                     (str(payment_id), datetime.now(timezone.utc).isoformat()))
        conn.commit()
    finally:
        conn.close()


def _enviar_licencia(destino: str, plan: str, payment_id, licencia: str,
                     token_descarga: str) -> bool:
    """Manda la licencia por mail. Devuelve si salió.

    El endpoint que llama a esto es público y no lleva firma, así que la
    licencia NO puede volver en el cuerpo de la respuesta: la recibiría quien
    hizo el POST, que no es necesariamente el comprador.
    """
    clave = os.environ.get("RESEND_API_KEY")
    if not clave or "@" not in (destino or ""):
        return False
    cuerpo = (
        "¡Gracias por tu compra!\n\n"
        f"Tu licencia de MV Kobra AI (plan {plan}):\n\n{licencia}\n\n"
        "Cómo activarla: abrí MV Kobra AI y pegala en la pantalla de activación.\n"
        f"Token de descarga: {token_descarga}\n\n"
        f"Nº de operación: {payment_id}\n"
    )
    try:
        r = requests.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {clave}",
                     "Content-Type": "application/json"},
            json={"from": os.environ.get("RESEND_FROM", "onboarding@resend.dev"),
                  "to": destino,
                  "subject": f"Tu licencia de MV Kobra AI (plan {plan})",
                  "text": cuerpo},
            timeout=15)
        return r.ok
    except requests.RequestException:
        return False


@app.post("/webhooks/mercadopago")
async def webhook_mercadopago(payload: dict):
    """
    Mismo criterio de seguridad que `api/verify-payment.js`: nunca confiar en
    el cuerpo del webhook a ciegas — se vuelve a consultar el pago contra la
    API real de MercadoPago con el Access Token del servidor.
    """
    if payload.get("type") != "payment":
        return {"ok": True, "ignorado": True}

    payment_id = str((payload.get("data") or {}).get("id") or "").strip()
    token = os.environ.get("MP_ACCESS_TOKEN")
    # Solo dígitos y sin ceros adelante: el id va en la URL de MercadoPago y es
    # la clave de `_ya_procesado`. Escribiendo el mismo pago de otra forma
    # ("0123", "123?x=1") se emitía otra licencia en cada aviso.
    if not re.fullmatch(r"[1-9][0-9]{0,24}", payment_id):
        raise HTTPException(400, "falta data.id en el webhook, o no es un número de pago")
    if not token:
        raise HTTPException(503, "MP_ACCESS_TOKEN no configurado en el servidor")

    r = requests.get(f"https://api.mercadopago.com/v1/payments/{payment_id}",
                     headers={"Authorization": f"Bearer {token}"}, timeout=15)
    if not r.ok:
        raise HTTPException(502, "no se pudo verificar el pago contra MercadoPago")
    pago = r.json()
    if pago.get("status") != "approved":
        return {"ok": True, "estado": pago.get("status")}

    md = pago.get("metadata") or {}
    if md.get("producto", "kobra") != "kobra":
        # Otro producto cobrado con la misma cuenta, que también llama "pro" o
        # "starter" a su plan: ver `api/_pago.js`.
        return {"ok": True, "ignorado": True}
    cliente_id = md.get("email") or md.get("cliente_id") or str(payment_id)

    # El plan sale de la metadata de NUESTRA preferencia. Si no es uno que
    # sepamos emitir, se avisa y se resuelve a mano.
    #
    # Antes esto caía a `starter` por defecto, y eso regalaba producto en dos
    # direcciones a la vez: un pago de Logística (US$79) no está en `PLANES`
    # —vive en `MODULOS_VENTA`— así que terminaba emitiendo Starter (US$690,
    # 365 días, con gobernanza y dax), y un pago sin metadata hacía lo mismo
    # por cualquier monto. El lado Node ya hacía lo correcto
    # (`api/_license.js`: "plan desconocido" y no emite); este era el que
    # regalaba.
    plan = md.get("plan")
    if plan in licencias.PLANES:
        emitir = lambda: licencias.emitir_licencia(cliente_id, plan)  # noqa: E731
    elif plan in licencias.MODULOS_VENTA:
        emitir = lambda: licencias.emitir_modulo(cliente_id, plan)    # noqa: E731
    elif plan in licencias.SERVICIOS_VENTA:
        # Soporte mensual: se registra quién pagó y hasta cuándo está
        # cubierto. No se firma ninguna licencia. Idempotente como el resto:
        # MercadoPago reintenta el aviso.
        if _ya_procesado(payment_id):
            return {"ok": True, "licencia": False, "servicio": plan, "repetido": True}
        dias = licencias.SERVICIOS_VENTA[plan]["dias"]
        hasta = (datetime.now(timezone.utc) + timedelta(days=dias)).date().isoformat()
        _marcar_procesado(payment_id)
        kauditoria.registrar("pago_servicio", {"payment_id": payment_id, "servicio": plan,
                                               "cliente": cliente_id, "hasta": hasta})
        return {"ok": True, "licencia": False, "servicio": plan, "hasta": hasta}
    else:
        kauditoria.registrar("pago_sin_plan_licenciable",
                             {"payment_id": payment_id, "plan": plan,
                              "cliente": cliente_id})
        return {"ok": True, "licencia": False, "motivo": "plan_no_licenciable"}

    # MercadoPago reintenta el aviso: sin esto, un mismo pago emitía una
    # licencia nueva (con otro vencimiento) y otro token de descarga en cada
    # reintento.
    if _ya_procesado(payment_id):
        return {"ok": True, "licencia": True, "repetido": True}

    lic = emitir()
    token_descarga = descargas.crear_token_descarga(cliente_id)
    _marcar_procesado(payment_id)
    kauditoria.registrar("licencia_emitida_pago", {"cliente": cliente_id, "plan": plan,
                                                    "payment_id": payment_id})
    enviada = _enviar_licencia(cliente_id, plan, payment_id, lic, token_descarga)
    if not enviada:
        # La licencia no se pierde: queda en el log del servicio para
        # reenviarla a mano. Lo que NO puede pasar es devolverla en el cuerpo
        # de la respuesta — este endpoint es público y no lleva firma, así que
        # el que recibe la respuesta es quien hizo el POST, no el comprador.
        print(f"[venta] licencia emitida y NO enviada — recuperar de acá. "
              f"payment_id={payment_id} plan={plan} cliente={cliente_id} "
              f"licencia={lic}", flush=True)
    return {"ok": True, "licencia": True, "enviada": enviada}


@app.get("/descargar/{token}")
async def descargar(token: str):
    r = descargas.validar_token_descarga(token)
    if not r["ok"]:
        raise HTTPException(403, r["error"])
    ruta = os.environ.get("KOBRA_INSTALADOR_PATH", os.path.join(ROOT, "dist", "MVKobraAI_Setup.exe"))
    if not os.path.exists(ruta):
        raise HTTPException(503, "El instalador todavía no está publicado en este servidor "
                                 "(configurá KOBRA_INSTALADOR_PATH).")
    return FileResponse(ruta, filename=os.path.basename(ruta))


@app.get("/salud")
async def salud():
    return {"ok": True, "servicio": "backend_venta"}
