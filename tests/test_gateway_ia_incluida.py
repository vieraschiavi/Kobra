"""
IA del vendedor por contrato: el gateway (`/gateway/llm`,
`/gateway/transcribir`) y el cliente que lo usa (`kobra/gateway.py`, enchufado
en `kobra/llm.py`, `kobra/voz.py` y `kobra/copiloto.py`).

Regla del dueño (10/12/2026): la IA la pone cada cliente, con su cuenta, el
proveedor y el modelo que elige. Ningún plan trae `apis_incluidas`; el
gateway solo responde a una licencia emitida a mano con esa feature
("contrato" en estos tests). Lo que se prueba acá es que esté APAGADO para
todos los planes y que, cuando se prende por contrato, tenga sus frenos.
Ninguna llamada sale a la red: se mockea `requests.post` en los dos lados.
"""

CONTRATO = "contrato"   # Pro + `apis_incluidas`, emitida a mano


def _emitir(licencias, sub, plan):
    if plan == CONTRATO:
        feats = [*licencias.PLANES["pro"]["features"], "apis_incluidas"]
        return licencias.emitir_licencia(sub, "pro", features=feats)
    return licencias.emitir_licencia(sub, plan)
import base64
import importlib

import pytest
from fastapi.testclient import TestClient

SECRETO = "secreto-de-prueba-para-firmar-licencias-largo"


class _Resp:
    def __init__(self, ok, cuerpo, status=200):
        self.ok = ok
        self._cuerpo = cuerpo
        self.status_code = status

    def json(self):
        return self._cuerpo

    def raise_for_status(self):
        if not self.ok:
            raise RuntimeError(f"HTTP {self.status_code}")


# ---------------------------------------------------------------------------
# Lado servidor (backend del vendedor)
# ---------------------------------------------------------------------------
@pytest.fixture
def servidor(tmp_path, monkeypatch):
    monkeypatch.setenv("KOBRA_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("KOBRA_USO_DB", str(tmp_path / "uso.db"))
    monkeypatch.setenv("KOBRA_LICENSE_SECRET", SECRETO)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "clave-anthropic-de-prueba")
    monkeypatch.setenv("OPENAI_API_KEY", "clave-openai-de-prueba")
    for v in ("KOBRA_GATEWAY_MODELO", "KOBRA_GATEWAY_TOKENS_MES", "KOBRA_GATEWAY_MIN_AUDIO_MES"):
        monkeypatch.delenv(v, raising=False)
    from kobra import config as kconfig
    importlib.reload(kconfig)
    from backend_venta import licencias, uso
    importlib.reload(licencias)
    importlib.reload(uso)
    from backend_venta import app as app_mod
    importlib.reload(app_mod)
    llamadas = []

    def falso_post(url, **kw):
        llamadas.append({"url": url, **kw})
        if "anthropic" in url:
            return _Resp(True, {"content": [{"type": "text", "text": " hola "}],
                                "usage": {"input_tokens": 40, "output_tokens": 10}})
        return _Resp(True, {"text": "pagaré el viernes", "duration": 90.0,
                            "segments": [{"start": 0, "end": 2, "text": "pagaré"}]})

    monkeypatch.setattr(app_mod.requests, "post", falso_post)

    def cabecera(plan):
        tok = _emitir(licencias, f"cli-{plan}", plan)
        return {"Authorization": f"Bearer {tok}"}

    return TestClient(app_mod.app), cabecera, llamadas, uso, app_mod


def test_basico_no_tiene_ia_incluida(servidor):
    client, cab, llamadas, _, _ = servidor
    r = client.post("/gateway/llm", json={"prompt": "hola"}, headers=cab("basico"))
    assert r.status_code == 403
    assert not llamadas, "sin la feature no puede salir ni una llamada pagada por el vendedor"


@pytest.mark.parametrize("plan", ["basico", "starter", "pro", "enterprise"])
def test_ningun_plan_del_catalogo_usa_la_ia_del_vendedor(servidor, plan):
    """La IA la pone cada cliente: ni el Pro ni el Enterprise prenden un
    gasto que paga el vendedor."""
    from backend_venta import licencias
    assert "apis_incluidas" not in licencias.PLANES[plan]["features"]
    client, cab, llamadas, _, _ = servidor
    r = client.post("/gateway/llm", json={"prompt": "hola"}, headers=cab(plan))
    assert r.status_code == 403
    assert "tu propia" in r.json()["detail"]
    assert not llamadas


def test_starter_trae_sus_claves_y_no_usa_el_gateway(servidor):
    client, cab, _, _, _ = servidor
    r = client.post("/gateway/llm", json={"prompt": "hola"}, headers=cab("starter"))
    assert r.status_code == 403


def test_pro_genera_texto_con_la_clave_del_vendedor(servidor):
    client, cab, llamadas, uso, _ = servidor
    r = client.post("/gateway/llm", json={"prompt": "redactá", "system": "sos cobrador"},
                    headers=cab(CONTRATO))
    assert r.status_code == 200, r.text
    assert r.json() == {"ok": True, "texto": "hola"}
    enviado = llamadas[0]["json"]
    assert enviado["system"] == "sos cobrador"
    assert llamadas[0]["headers"]["x-api-key"] == "clave-anthropic-de-prueba"
    # Se mide, pero NO como gestión: si no, cada redacción le comería el cupo.
    assert uso.consumo_ia_mes("cli-contrato")["tokens"] == 50
    assert uso.gestiones_mes("cli-contrato") == 0


def test_el_modelo_y_el_techo_de_tokens_los_pone_el_servidor(servidor):
    client, cab, llamadas, _, _ = servidor
    r = client.post("/gateway/llm",
                    json={"prompt": "x", "max_tokens": 999999, "model": "el-mas-caro"},
                    headers=cab(CONTRATO))
    assert r.status_code == 200
    enviado = llamadas[0]["json"]
    assert enviado["max_tokens"] == 1500
    assert enviado["model"] != "el-mas-caro"


@pytest.mark.parametrize("cuerpo,codigo", [
    ({}, 400),
    ({"prompt": "   "}, 400),
    ({"prompt": 123}, 400),
    ({"prompt": "x", "system": ["no"]}, 400),
    ({"prompt": "x", "max_tokens": "muchos"}, 400),
    ({"prompt": "x" * 120_001}, 413),
    ({"prompt": "x", "system": "s" * 60_001}, 413),
])
def test_entradas_invalidas_no_llegan_al_proveedor(servidor, cuerpo, codigo):
    client, cab, llamadas, _, _ = servidor
    r = client.post("/gateway/llm", json=cuerpo, headers=cab(CONTRATO))
    assert r.status_code == codigo
    assert not llamadas


def test_presupuesto_mensual_agotado_corta(servidor, monkeypatch):
    client, cab, llamadas, _, _ = servidor
    monkeypatch.setenv("KOBRA_GATEWAY_TOKENS_MES", "50")
    h = cab(CONTRATO)
    assert client.post("/gateway/llm", json={"prompt": "a"}, headers=h).status_code == 200
    r = client.post("/gateway/llm", json={"prompt": "b"}, headers=h)
    assert r.status_code == 429
    assert len(llamadas) == 1


def test_sin_clave_en_el_servidor_503(servidor, monkeypatch):
    client, cab, _, _, _ = servidor
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    r = client.post("/gateway/llm", json={"prompt": "a"}, headers=cab(CONTRATO))
    assert r.status_code == 503


def test_ritmo_por_licencia(servidor):
    client, cab, _, _, app_mod = servidor
    h = cab(CONTRATO)
    codigos = [client.post("/gateway/llm", json={"prompt": "a"}, headers=h).status_code
               for _ in range(app_mod._ritmo_ia.permitidos + 1)]
    assert codigos[-1] == 429 and codigos[0] == 200


def test_transcribir_pro(servidor):
    client, cab, llamadas, uso, _ = servidor
    audio = base64.b64encode(b"RIFF....WAVEfmt ").decode()
    r = client.post("/gateway/transcribir",
                    json={"audio_b64": audio, "nombre": "../../etc/passwd", "idioma": "es"},
                    headers=cab(CONTRATO))
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["text"] == "pagaré el viernes" and d["segments"]
    nombre_enviado = llamadas[0]["files"]["file"][0]
    assert "/" not in nombre_enviado
    assert llamadas[0]["data"]["response_format"] == "verbose_json"
    assert uso.consumo_ia_mes("cli-contrato")["minutos_audio"] == 1.5
    assert uso.gestiones_mes("cli-contrato") == 0


@pytest.mark.parametrize("cuerpo,codigo", [
    ({}, 400),
    ({"audio_b64": "no es base64 !!"}, 400),
    ({"audio_b64": "AAAA", "idioma": "español"}, 400),
])
def test_transcribir_entradas_invalidas(servidor, cuerpo, codigo):
    client, cab, llamadas, _, _ = servidor
    r = client.post("/gateway/transcribir", json=cuerpo, headers=cab(CONTRATO))
    assert r.status_code == codigo
    assert not llamadas


def test_transcribir_minutos_agotados(servidor, monkeypatch):
    client, cab, _, _, _ = servidor
    monkeypatch.setenv("KOBRA_GATEWAY_MIN_AUDIO_MES", "1")
    h = cab(CONTRATO)
    audio = base64.b64encode(b"audio").decode()
    assert client.post("/gateway/transcribir", json={"audio_b64": audio}, headers=h).status_code == 200
    assert client.post("/gateway/transcribir", json={"audio_b64": audio}, headers=h).status_code == 429


def test_sin_licencia_401(servidor):
    client, _, _, _, _ = servidor
    r = client.post("/gateway/llm", json={"prompt": "a"}, headers={"Authorization": "Bearer basura"})
    assert r.status_code == 401


# ---------------------------------------------------------------------------
# Lado cliente (programa instalado)
# ---------------------------------------------------------------------------
@pytest.fixture
def cliente(tmp_path, monkeypatch):
    """Programa instalado con licencia `plan`, sin claves propias."""
    monkeypatch.setenv("KOBRA_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("KOBRA_DATA_DIR", str(tmp_path / "datos"))
    monkeypatch.setenv("KOBRA_LICENSE_SECRET", SECRETO)
    monkeypatch.delenv("KOBRA_OWNER_TOKEN", raising=False)
    for v in ("ANTHROPIC_API_KEY", "GEMINI_API_KEY", "OPENAI_API_KEY", "XAI_API_KEY",
              "KOBRA_GATEWAY_URL"):
        monkeypatch.delenv(v, raising=False)
    from kobra import config as kconfig
    importlib.reload(kconfig)
    from kobra import edicion, gateway, llm, plan
    for m in (edicion, plan, gateway, llm):
        importlib.reload(m)

    def instalar(nombre_plan=None, url="https://gw.ejemplo.com"):
        if nombre_plan:
            from backend_venta import licencias
            tok = _emitir(licencias, "cli", nombre_plan)
            kconfig.guardar_extra(edicion.CLAVE_TOKEN, tok)
        if url:
            kconfig.guardar_extra(gateway.CLAVE_URL, url)
        importlib.reload(plan)
        return gateway, llm

    yield instalar, monkeypatch
    # `kobra.plan` cachea los claims unos segundos: sin esto, la licencia de
    # este test la ve el siguiente (que no recarga el módulo).
    from kobra import plan as kplan
    kplan._cache_claims["vence"] = 0.0
    kplan._cache_owner["vence"] = 0.0


@pytest.mark.parametrize("url,esperado", [
    ("https://gw.ejemplo.com/", "https://gw.ejemplo.com"),
    ("http://gw.ejemplo.com", None),          # la licencia viaja como Bearer
    ("http://localhost:8100", "http://localhost:8100"),
    ("ftp://gw.ejemplo.com", None),
    ("https://", None),
])
def test_url_solo_https_salvo_localhost(cliente, url, esperado):
    instalar, _ = cliente
    gateway, _ = instalar(None, url=url)
    assert gateway.url() == esperado


def test_disponible_exige_licencia_con_la_feature(cliente):
    instalar, _ = cliente
    gateway, _ = instalar(None)
    assert gateway.disponible() is False          # sin licencia
    gateway, _ = instalar("basico")
    assert gateway.disponible() is False          # licencia sin apis_incluidas
    gateway, _ = instalar(CONTRATO)
    assert gateway.disponible() is True


def test_llm_cae_al_gateway_solo_sin_clave_propia(cliente):
    instalar, mp = cliente
    gateway, llm = instalar(CONTRATO)
    pedidos = []

    def falso_post(url, **kw):
        pedidos.append((url, kw))
        return _Resp(True, {"ok": True, "texto": "redactado por el gateway"})

    mp.setattr(gateway.requests, "post", falso_post)
    assert llm.disponible() is True
    assert llm.generar("hola", system="s", max_tokens=99) == "redactado por el gateway"
    url, kw = pedidos[0]
    assert url == "https://gw.ejemplo.com/gateway/llm"
    assert kw["headers"]["Authorization"].startswith("Bearer ")
    assert kw["json"] == {"prompt": "hola", "system": "s", "max_tokens": 99}

    # Quien pasa una clave explícita quiso usar ESA: no hay caída al gateway.
    assert llm.disponible(api_key="corta") is False
    assert llm.generar("hola", api_key="corta") is None
    assert len(pedidos) == 1


def test_la_clave_propia_manda_sobre_el_gateway(cliente):
    instalar, mp = cliente
    gateway, llm = instalar(CONTRATO)
    mp.setenv("ANTHROPIC_API_KEY", "clave-propia-del-cliente")
    urls = []

    def falso_post(url, **kw):
        urls.append(url)
        return _Resp(True, {"content": [{"text": "propia"}]})

    mp.setattr(gateway.requests, "post", falso_post)
    mp.setattr(llm.requests, "post", falso_post)
    assert llm.generar("hola") == "propia"
    assert urls == ["https://api.anthropic.com/v1/messages"]


def test_basico_sin_claves_sigue_degradando_a_plantillas(cliente):
    instalar, _ = cliente
    _, llm = instalar("basico")
    assert llm.disponible() is False
    assert llm.generar("hola") is None


def test_gateway_caido_devuelve_none_no_revienta(cliente):
    instalar, mp = cliente
    gateway, llm = instalar(CONTRATO)
    mp.setattr(gateway.requests, "post",
               lambda *a, **k: _Resp(False, {"detail": "presupuesto agotado"}, 429))
    assert llm.generar("hola") is None
    with pytest.raises(RuntimeError, match="429"):
        llm.generar("hola", lanzar=True)


def test_whisper_del_copiloto_y_de_voz_usan_el_gateway(cliente, tmp_path):
    instalar, mp = cliente
    gateway, _ = instalar(CONTRATO)
    audio = tmp_path / "llamada.wav"
    audio.write_bytes(b"RIFF....WAVE")
    mp.setattr(gateway.requests, "post", lambda url, **kw: _Resp(True, {
        "ok": True, "text": "pago el lunes", "duration": 3.0,
        "segments": [{"start": 0.0, "end": 3.0, "text": "pago el lunes"}]}))
    from kobra import copiloto, voz
    assert voz.whisper_disponible() is True
    assert copiloto.transcribir_audio(str(audio)) == "pago el lunes"
    assert voz._whisper_segmentos(str(audio))[0]["text"] == "pago el lunes"


def test_una_llamada_larga_entra_igual_que_con_clave_propia(servidor):
    """Con clave propia, la evaluación de una llamada de 20 minutos y el
    esquema de una base mediana funcionan; el gateway no puede ser peor."""
    client, cab, llamadas, _, _ = servidor
    r = client.post("/gateway/llm", json={"prompt": "x" * 40_000, "system": "e" * 20_000},
                    headers=cab(CONTRATO))
    assert r.status_code == 200
    assert len(llamadas) == 1


def test_licencia_pro_comun_no_llega_al_proveedor(servidor):
    """Una licencia Pro (incluidas las viejas, con la lista anterior de
    features) no consume la clave del vendedor."""
    client, _, llamadas, _, _ = servidor
    from backend_venta import licencias
    vieja = licencias.emitir_licencia(
        "cli-viejo", "pro", features=["voz", "whatsapp", "copiloto", "erp", "excedente"])
    r = client.post("/gateway/llm", json={"prompt": "a"},
                    headers={"Authorization": f"Bearer {vieja}"})
    assert r.status_code == 403 and not llamadas


def test_la_licencia_trae_firmada_la_url_del_gateway(cliente, monkeypatch):
    """El instalador público no trae `edicion.json`: la URL tiene que llegar
    adentro de la licencia que el cliente pega."""
    instalar, mp = cliente
    mp.setenv("KOBRA_GATEWAY_URL", "https://gw.vendedor.com/")
    from backend_venta import licencias
    assert "gw" not in licencias.validar_licencia(licencias.emitir_licencia("b", "basico"))
    gateway, llm = instalar(CONTRATO, url=None)
    mp.delenv("KOBRA_GATEWAY_URL")
    assert gateway.url() == "https://gw.vendedor.com"
    assert gateway.disponible() is True


def test_la_url_de_la_licencia_tiene_que_ser_https(cliente, monkeypatch):
    instalar, mp = cliente
    mp.setenv("KOBRA_GATEWAY_URL", "http://gw.vendedor.com")
    gateway, _ = instalar(CONTRATO, url=None)
    mp.delenv("KOBRA_GATEWAY_URL")
    assert gateway.url() is None and gateway.disponible() is False


def test_cliente_pro_sin_clave_no_usa_la_ia_del_vendedor(cliente):
    """Pro sin clave propia: degrada a plantillas, no gasta del vendedor —
    aunque tenga la URL del gateway a mano."""
    instalar, _ = cliente
    gateway, llm = instalar("pro")
    assert gateway.disponible() is False
    assert llm.disponible() is False
    assert llm.generar("hola") is None


def test_licencia_pro_vieja_tampoco_se_pasa_del_cupo(cliente):
    instalar, _ = cliente
    from backend_venta import licencias
    from kobra import config as kconfig
    from kobra import edicion
    gateway, _ = instalar(None)
    vieja = licencias.emitir_licencia("v", "pro", features=["voz", "copiloto", "excedente"])
    kconfig.guardar_extra(edicion.CLAVE_TOKEN, vieja)
    from kobra import plan as kplan
    importlib.reload(kplan)
    assert gateway.disponible() is False
    assert kplan.admite_excedente() is False


def test_configuracion_muestra_la_clave_propia_no_el_gateway(cliente):
    """La pantalla de Configuración dice "falta la key" mientras el cliente
    no cargó la suya, aunque por contrato haya IA del vendedor."""
    instalar, mp = cliente
    _, llm = instalar(CONTRATO)
    assert llm.disponible() is True
    assert llm.clave_propia("anthropic") is False
    mp.setenv("ANTHROPIC_API_KEY", "clave-propia-del-cliente")
    assert llm.clave_propia("anthropic") is True
