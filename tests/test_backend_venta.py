# © 2026 Martín Viera. Todos los derechos reservados.

"""
Tests del backend de venta (licencias JWT + gateway medido + descargas +
webhook de pago). Ver backend_venta/app.py.
"""
import importlib

import jwt
import pytest
from fastapi.testclient import TestClient

from kobra import auditoria as kauditoria


@pytest.fixture
def entorno(tmp_path, monkeypatch):
    """Aísla config (licencia/secretos) y base de uso en un tmp_path por test."""
    monkeypatch.setenv("KOBRA_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("KOBRA_USO_DB", str(tmp_path / "uso.db"))
    monkeypatch.delenv("KOBRA_LICENSE_SECRET", raising=False)
    monkeypatch.delenv("KOBRA_BACKEND_ADMIN_TOKEN", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("MP_ACCESS_TOKEN", raising=False)

    from kobra import config as kconfig
    importlib.reload(kconfig)
    from backend_venta import descargas, licencias, uso
    importlib.reload(licencias)
    importlib.reload(uso)
    importlib.reload(descargas)
    from backend_venta import app as app_mod
    importlib.reload(app_mod)
    return app_mod, licencias, uso, descargas


def test_licencia_roundtrip(entorno):
    app_mod, licencias, uso, descargas = entorno
    tok = licencias.emitir_licencia("cliente@mail.com", "pro")
    claims = licencias.validar_licencia(tok)
    assert claims["sub"] == "cliente@mail.com"
    assert claims["plan"] == "pro"
    assert claims["cupo_mensual"] == licencias.PLANES["pro"]["cupo_mensual"]
    assert "copiloto" in claims["features"]


def test_plan_basico_entrada_mensual(entorno):
    # Plan de entrada: US$99/mes, 300 gestiones, mensual (30 días). El precio se
    # realineó al ancla del mercado LATAM (Moonflow: US$79 el plan de entrada,
    # US$399/499 los superiores, con tokens de IA facturados aparte).
    app_mod, licencias, uso, descargas = entorno
    cfg = licencias.PLANES["basico"]
    assert cfg["precio"] == 99.0 and cfg["cupo_mensual"] == 300 and cfg["dias"] == 30
    tok = licencias.emitir_licencia("pyme@mail.com", "basico")
    claims = licencias.validar_licencia(tok)
    assert claims["plan"] == "basico" and claims["cupo_mensual"] == 300
    # sin "excedente": ningún plan factura gestiones extra
    assert "excedente" not in claims["features"]


def test_licencia_invalida_no_valida(entorno):
    app_mod, licencias, uso, descargas = entorno
    with pytest.raises(jwt.PyJWTError):
        licencias.validar_licencia("esto.no.es_un_jwt_valido")
    r = licencias.licencia_activa("token-basura")
    assert r["ok"] is False and "licencia_invalida" in r["error"]


def test_emitir_requiere_admin_token(entorno):
    app_mod, licencias, uso, descargas = entorno
    client = TestClient(app_mod.app)
    r = client.post("/licencias/emitir", json={"cliente_id": "x", "plan": "pro"},
                    headers={"Authorization": "Bearer incorrecto"})
    assert r.status_code == 403

    admin_tok = app_mod._admin_token()
    r = client.post("/licencias/emitir", json={"cliente_id": "x", "plan": "pro"},
                    headers={"Authorization": f"Bearer {admin_tok}"})
    assert r.status_code == 200
    assert "licencia" in r.json()


def test_gateway_rechaza_licencia_invalida(entorno):
    app_mod, licencias, uso, descargas = entorno
    client = TestClient(app_mod.app)
    r = client.get("/licencias/estado", headers={"Authorization": "Bearer no-existe"})
    assert r.status_code == 401


def test_gateway_claude_sin_key_da_503(entorno):
    app_mod, licencias, uso, descargas = entorno
    client = TestClient(app_mod.app)
    lic = licencias.emitir_licencia("cliente@mail.com", "pro")
    r = client.post("/gateway/claude", json={"texto": "hola"},
                    headers={"Authorization": f"Bearer {lic}"})
    assert r.status_code == 503


def test_gateway_tts_requiere_feature_voz_premium(entorno):
    """"voz_premium" (ElevenLabs) no viene en ningún plan por default — a
    diferencia de "voz" (Twilio/Polly), tiene costo real por uso."""
    app_mod, licencias, uso, descargas = entorno
    client = TestClient(app_mod.app)
    lic = licencias.emitir_licencia("cliente@mail.com", "enterprise")
    r = client.post("/gateway/tts", json={"texto": "hola", "voice_id": "v1"},
                    headers={"Authorization": f"Bearer {lic}"})
    assert r.status_code == 403


def test_gateway_tts_sin_key_da_503(entorno):
    app_mod, licencias, uso, descargas = entorno
    client = TestClient(app_mod.app)
    lic = licencias.emitir_licencia("cliente@mail.com", "pro",
                                    features=[*licencias.PLANES["pro"]["features"], "voz_premium"])
    r = client.post("/gateway/tts", json={"texto": "hola", "voice_id": "v1"},
                    headers={"Authorization": f"Bearer {lic}"})
    assert r.status_code == 503


def test_gateway_tts_ok_registra_uso_y_costo(entorno, monkeypatch):
    app_mod, licencias, uso, descargas = entorno
    monkeypatch.setenv("ELEVENLABS_API_KEY", "sk-fake-000111")

    from kobra import voz_tts
    monkeypatch.setattr(voz_tts, "sintetizar", lambda texto, voice_id, api_key=None:
                        {"ok": True, "audio": b"\x00\x01audio-falso", "caracteres": len(texto),
                         "costo_est_usd": voz_tts.costo_estimado_usd(texto), "error": None})

    client = TestClient(app_mod.app)
    lic = licencias.emitir_licencia("cliente@mail.com", "pro",
                                    features=[*licencias.PLANES["pro"]["features"], "voz_premium"])
    r = client.post("/gateway/tts", json={"texto": "Hola, ¿cómo está?", "voice_id": "v1"},
                    headers={"Authorization": f"Bearer {lic}"})
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True and data["caracteres"] == len("Hola, ¿cómo está?")
    assert data["costo_est_usd"] > 0

    resumen = uso.uso_mes("cliente@mail.com")
    assert resumen["unidades"] == len("Hola, ¿cómo está?")
    assert resumen["costo_est"] > 0


def test_gateway_no_implementado_da_501(entorno):
    app_mod, licencias, uso, descargas = entorno
    client = TestClient(app_mod.app)
    lic = licencias.emitir_licencia("cliente@mail.com", "pro")
    for ruta in ("/gateway/twilio", "/gateway/whatsapp"):
        r = client.post(ruta, json={}, headers={"Authorization": f"Bearer {lic}"})
        assert r.status_code == 501


def test_cupo_agotado_bloquea_antes_que_el_501(entorno):
    """El chequeo de cupo corre antes que la lógica del endpoint: un plan sin
    cupo restante debe dar 402, incluso en un gateway todavía no implementado."""
    app_mod, licencias, uso, descargas = entorno
    client = TestClient(app_mod.app)
    lic = licencias.emitir_licencia("cliente@mail.com", "trial")
    cupo = licencias.validar_licencia(lic)["cupo_mensual"]
    for _ in range(cupo):
        uso.registrar_uso("cliente@mail.com", canal="claude", unidades=1)
    r = client.post("/gateway/twilio", json={}, headers={"Authorization": f"Bearer {lic}"})
    assert r.status_code == 402


def test_plan_enterprise_sin_tope_no_bloquea_por_cupo(entorno):
    app_mod, licencias, uso, descargas = entorno
    client = TestClient(app_mod.app)
    lic = licencias.emitir_licencia("banco@mail.com", "enterprise", cupo_mensual=None)
    for _ in range(500):
        uso.registrar_uso("banco@mail.com", canal="claude", unidades=1)
    r = client.post("/gateway/twilio", json={}, headers={"Authorization": f"Bearer {lic}"})
    assert r.status_code == 501  # no da 402: pasó el chequeo de cupo


def test_uso_mes_agrega_correctamente(entorno):
    app_mod, licencias, uso, descargas = entorno
    uso.registrar_uso("c1", canal="claude", tok_in=100, tok_out=50, costo_est=0.01)
    uso.registrar_uso("c1", canal="claude", tok_in=200, tok_out=80, costo_est=0.02)
    resumen = uso.uso_mes("c1")
    assert resumen["gestiones"] == 2
    assert resumen["tok_in"] == 300
    assert resumen["tok_out"] == 130
    assert round(resumen["costo_est"], 2) == 0.03


def test_token_descarga_un_solo_uso(entorno):
    app_mod, licencias, uso, descargas = entorno
    tok = descargas.crear_token_descarga("cliente@mail.com")
    r1 = descargas.validar_token_descarga(tok)
    assert r1["ok"] is True and r1["cliente_id"] == "cliente@mail.com"
    r2 = descargas.validar_token_descarga(tok)
    assert r2["ok"] is False and r2["error"] == "token_ya_usado"


def test_token_descarga_inexistente(entorno):
    app_mod, licencias, uso, descargas = entorno
    r = descargas.validar_token_descarga("no-existe")
    assert r["ok"] is False and r["error"] == "token_no_existe"


def test_descargar_sin_token_valido_da_403(entorno):
    app_mod, licencias, uso, descargas = entorno
    client = TestClient(app_mod.app)
    r = client.get("/descargar/token-que-no-existe")
    assert r.status_code == 403


def test_webhook_ignora_eventos_no_payment(entorno):
    app_mod, licencias, uso, descargas = entorno
    client = TestClient(app_mod.app)
    r = client.post("/webhooks/mercadopago", json={"type": "merchant_order"})
    assert r.status_code == 200
    assert r.json() == {"ok": True, "ignorado": True}


def test_webhook_sin_mp_token_falla_controlado(entorno):
    app_mod, licencias, uso, descargas = entorno
    client = TestClient(app_mod.app)
    r = client.post("/webhooks/mercadopago", json={"type": "payment", "data": {"id": "123"}})
    assert r.status_code == 503


def test_salud():
    from backend_venta.app import app
    r = TestClient(app).get("/salud")
    assert r.status_code == 200 and r.json()["ok"] is True


def test_cupo_concurrente_no_deja_pasar_de_mas(entorno):
    """Regresión: chequear cupo y registrar uso en pasos separados dejaba que
    pedidos concurrentes del mismo cliente pasaran el chequeo antes de que
    ninguno registrara uso — un cupo de 10 dejaba pasar 22 de 30 pedidos
    simultáneos. uso.lock_cliente() serializa check+registro por cliente."""
    import concurrent.futures
    app_mod, licencias, uso, descargas = entorno

    cliente = "cliente-cupo@mail.com"
    cupo = 10

    def intentar(i):
        with uso.lock_cliente(cliente):
            if uso.gestiones_mes(cliente) >= cupo:
                return "bloqueado"
            uso.registrar_uso(cliente, canal="claude", unidades=1)
            return "permitido"

    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as ex:
        resultados = list(ex.map(intentar, range(30)))

    assert resultados.count("permitido") == cupo
    assert uso.gestiones_mes(cliente) == cupo


# --- El camino real del webhook: pago aprobado / rechazado / plan inválido -
# Antes, `test_webhook_ignora_eventos_no_payment` y
# `test_webhook_sin_mp_token_falla_controlado` solo probaban los cortocircuitos
# PREVIOS a consultar MercadoPago. El camino real —pago aprobado de verdad
# emite licencia, uno rechazado NO— nunca corría en un test.
class _RespuestaFalsaMP:
    def __init__(self, ok, cuerpo):
        self.ok = ok
        self._cuerpo = cuerpo

    def json(self):
        return self._cuerpo


def test_webhook_pago_aprobado_emite_licencia_y_token(entorno, monkeypatch):
    app_mod, licencias, uso, descargas = entorno
    monkeypatch.setenv("MP_ACCESS_TOKEN", "TEST-token")
    monkeypatch.setattr(
        app_mod.requests, "get",
        lambda *a, **k: _RespuestaFalsaMP(True, {
            "status": "approved",
            "metadata": {"plan": "pro", "email": "compra@mail.com"},
        }))
    client = TestClient(app_mod.app)
    r = client.post("/webhooks/mercadopago", json={"type": "payment", "data": {"id": "999"}})
    assert r.status_code == 200
    body = r.json()
    assert body["ok"] is True
    assert body["licencia"] is True, "un pago aprobado tiene que emitir una licencia"
    # La licencia ya NO vuelve en la respuesta: este endpoint es público y sin
    # firma, así que el que la recibiría es quien hizo el POST. Se emite, se
    # manda por mail y se deja rastro en la auditoría — eso es lo que se
    # verifica acá.
    assert "token_descarga" not in body
    entradas = kauditoria.leer()
    emitidas = [e for e in entradas if e.get("accion") == "licencia_emitida_pago"]
    assert emitidas, "el pago aprobado no dejó asiento de licencia emitida"
    assert emitidas[-1]["detalle"]["plan"] == "pro"


@pytest.mark.parametrize("estado", ["pending", "rejected", "in_process"])
def test_webhook_pago_no_aprobado_no_emite_nada(entorno, monkeypatch, estado):
    """El caso simétrico al de arriba: si MercadoPago dice que el pago NO
    está aprobado, no puede salir ninguna licencia — regalar el producto es
    el peor bug posible acá."""
    app_mod, licencias, uso, descargas = entorno
    monkeypatch.setenv("MP_ACCESS_TOKEN", "TEST-token")
    monkeypatch.setattr(
        app_mod.requests, "get",
        lambda *a, **k: _RespuestaFalsaMP(True, {
            "status": estado, "metadata": {"plan": "pro"}}))
    client = TestClient(app_mod.app)
    r = client.post("/webhooks/mercadopago", json={"type": "payment", "data": {"id": "888"}})
    assert r.status_code == 200
    body = r.json()
    assert "licencia" not in body
    assert body["estado"] == estado


def test_webhook_mercadopago_responde_error_http(entorno, monkeypatch):
    app_mod, licencias, uso, descargas = entorno
    monkeypatch.setenv("MP_ACCESS_TOKEN", "TEST-token")
    monkeypatch.setattr(app_mod.requests, "get", lambda *a, **k: _RespuestaFalsaMP(False, {}))
    client = TestClient(app_mod.app)
    r = client.post("/webhooks/mercadopago", json={"type": "payment", "data": {"id": "777"}})
    assert r.status_code == 502


def test_webhook_plan_desconocido_no_emite_nada(entorno, monkeypatch):
    """Si `metadata.plan` trae algo que no está en el catálogo, no se emite.

    Este test decía lo contrario: que caer a `starter` era "más seguro que
    reventar". No lo era — `starter` es el plan de US$690, así que el fallback
    convertía cualquier pago no reconocido (un módulo de US$79, un link suelto
    por cualquier monto) en la licencia más cara del catálogo. El lado Node ya
    hacía lo correcto; este era el que regalaba."""
    app_mod, licencias, uso, descargas = entorno
    monkeypatch.setenv("MP_ACCESS_TOKEN", "TEST-token")
    monkeypatch.setattr(
        app_mod.requests, "get",
        lambda *a, **k: _RespuestaFalsaMP(True, {
            "status": "approved", "metadata": {"plan": "plan-que-no-existe"}}))
    client = TestClient(app_mod.app)
    r = client.post("/webhooks/mercadopago", json={"type": "payment", "data": {"id": "666"}})
    assert r.status_code == 200
    d = r.json()
    assert d["licencia"] is False
    assert d["motivo"] == "plan_no_licenciable"


def test_emitir_licencia_con_plan_invalido_da_400(entorno):
    app_mod, licencias, uso, descargas = entorno
    token = app_mod._admin_token()
    client = TestClient(app_mod.app)
    r = client.post("/licencias/emitir",
                    json={"cliente_id": "x@mail.com", "plan": "plan-inventado"},
                    headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 400


# ---------------------------------------------------------------------------
# El webhook de pago: qué licencia emite y a quién se la da
#
# Este endpoint es público y no lleva firma. Antes de estos tests emitía plan
# `starter` (US$690) ante cualquier metadata que no reconociera —incluida la
# de un módulo de US$79 y la de un pago sin metadata— y devolvía la licencia
# en el cuerpo de la respuesta, o sea a quien hiciera el POST.
# ---------------------------------------------------------------------------
def _pago(monkeypatch, app_mod, **campos):
    """Simula la respuesta de la API de MercadoPago para un pago aprobado."""
    base = {"status": "approved", "metadata": {}}
    base.update(campos)

    class _R:
        ok = True

        @staticmethod
        def json():
            return base

    monkeypatch.setenv("MP_ACCESS_TOKEN", "TEST-token-de-prueba")
    monkeypatch.setattr(app_mod.requests, "get", lambda *a, **k: _R())


def test_un_pago_de_modulo_no_emite_el_plan_caro(entorno, monkeypatch):
    """Logística son US$79 y vive en MODULOS_VENTA, no en PLANES. El fallback
    a `starter` convertía esa compra en una licencia de US$690 con gobernanza
    y dax, por 365 días."""
    app_mod, licencias, uso, descargas = entorno
    _pago(monkeypatch, app_mod,
          metadata={"plan": "logistica", "email": "distribuidora@ejemplo.com"})
    r = TestClient(app_mod.app).post(
        "/webhooks/mercadopago", json={"type": "payment", "data": {"id": "5001"}})
    assert r.status_code == 200
    d = r.json()
    assert d["licencia"] is True
    assert "starter" not in str(d)


def test_un_pago_sin_plan_no_regala_una_licencia(entorno, monkeypatch):
    """Sin metadata —un link de pago suelto, por cualquier monto— antes salía
    `starter`. Ahora se avisa y se resuelve a mano."""
    app_mod, licencias, uso, descargas = entorno
    _pago(monkeypatch, app_mod, metadata={})
    r = TestClient(app_mod.app).post(
        "/webhooks/mercadopago", json={"type": "payment", "data": {"id": "5002"}})
    assert r.status_code == 200
    d = r.json()
    assert d["licencia"] is False, "un pago sin plan no puede llevarse una licencia"
    assert d["motivo"] == "plan_no_licenciable"


def test_la_licencia_nunca_vuelve_en_la_respuesta(entorno, monkeypatch):
    """El endpoint no está autenticado: quien recibe la respuesta es quien hizo
    el POST, no necesariamente el comprador."""
    app_mod, licencias, uso, descargas = entorno
    _pago(monkeypatch, app_mod,
          metadata={"plan": "basico", "email": "comprador@ejemplo.com"})
    r = TestClient(app_mod.app).post(
        "/webhooks/mercadopago", json={"type": "payment", "data": {"id": "5003"}})
    cuerpo = r.json()
    assert "licencia" in cuerpo
    assert cuerpo["licencia"] is True, "tiene que decir que emitió, no qué emitió"
    # Ningún JWT en la respuesta: un token tiene tres partes separadas por punto.
    for valor in cuerpo.values():
        assert not (isinstance(valor, str) and valor.count(".") == 2 and len(valor) > 60), \
            f"la licencia volvió en la respuesta: {valor!r}"
    assert "token_descarga" not in cuerpo


def test_el_mismo_pago_avisado_dos_veces_emite_una_sola_licencia(entorno, monkeypatch):
    """MercadoPago reintenta. Sin deduplicación, cada reintento emitía otra
    licencia (con otro vencimiento) y otro token de descarga."""
    app_mod, licencias, uso, descargas = entorno
    _pago(monkeypatch, app_mod,
          metadata={"plan": "basico", "email": "comprador@ejemplo.com"})
    cli = TestClient(app_mod.app)
    aviso = {"type": "payment", "data": {"id": "5004"}}
    primera = cli.post("/webhooks/mercadopago", json=aviso).json()
    segunda = cli.post("/webhooks/mercadopago", json=aviso).json()
    assert primera["licencia"] is True
    assert segunda.get("repetido") is True, "el reintento volvió a emitir"


@pytest.mark.parametrize("disfraz", ["0999", "999?x=1", "999/../999", "999 9", "-999", "٩٩٩"])
def test_webhook_rechaza_un_numero_de_pago_disfrazado(entorno, monkeypatch, disfraz):
    """El id va en la URL de MercadoPago y es la clave que evita emitir dos
    veces: escrito de otra forma, el mismo pago daba otra licencia."""
    app_mod, _licencias, _uso, _descargas = entorno
    monkeypatch.setenv("MP_ACCESS_TOKEN", "TEST-token")
    consultas = []
    monkeypatch.setattr(
        app_mod.requests, "get",
        lambda url, **k: consultas.append(url) or _RespuestaFalsaMP(True, {
            "status": "approved", "metadata": {"plan": "pro", "email": "compra@mail.com"}}))
    r = TestClient(app_mod.app).post(
        "/webhooks/mercadopago", json={"type": "payment", "data": {"id": disfraz}})
    assert r.status_code == 400
    assert consultas == [], "se consultó a MercadoPago con un id sin validar"


def test_webhook_ignora_el_pago_de_otro_producto(entorno, monkeypatch):
    """Por la misma cuenta se cobran otros productos con un plan «pro»."""
    app_mod, _licencias, _uso, _descargas = entorno
    monkeypatch.setenv("MP_ACCESS_TOKEN", "TEST-token")
    monkeypatch.setattr(
        app_mod.requests, "get",
        lambda *a, **k: _RespuestaFalsaMP(True, {
            "status": "approved",
            "metadata": {"plan": "pro", "producto": "otro", "email": "compra@mail.com"}}))
    r = TestClient(app_mod.app).post(
        "/webhooks/mercadopago", json={"type": "payment", "data": {"id": "4321"}})
    assert r.json() == {"ok": True, "ignorado": True}


def test_webhook_pago_de_soporte_no_emite_licencia(entorno, monkeypatch):
    """El soporte mensual de Starter (US$49) se cobra pero no se licencia: el
    cliente ya tiene su licencia de 365 días. Antes caía en "plan no
    licenciable" y quedaba como un pago para resolver a mano."""
    app_mod, licencias, uso, descargas = entorno
    assert licencias.SERVICIOS_VENTA["soporte_starter"]["precio"] == 49.0
    monkeypatch.setenv("MP_ACCESS_TOKEN", "TEST-token")
    monkeypatch.setattr(
        app_mod.requests, "get",
        lambda *a, **k: _RespuestaFalsaMP(True, {
            "status": "approved", "metadata": {"plan": "soporte_starter"}}))
    client = TestClient(app_mod.app)
    r = client.post("/webhooks/mercadopago", json={"type": "payment", "data": {"id": "4949"}})
    assert r.status_code == 200
    d = r.json()
    assert d["licencia"] is False
    assert d["servicio"] == "soporte_starter"
    assert len(d["hasta"]) == 10


def test_webhook_pago_de_soporte_es_idempotente(entorno, monkeypatch):
    """MercadoPago reintenta el aviso: el mismo pago de soporte se registra
    una sola vez."""
    app_mod, licencias, uso, descargas = entorno
    monkeypatch.setenv("MP_ACCESS_TOKEN", "TEST-token")
    monkeypatch.setattr(
        app_mod.requests, "get",
        lambda *a, **k: _RespuestaFalsaMP(True, {
            "status": "approved", "metadata": {"plan": "soporte_starter"}}))
    client = TestClient(app_mod.app)
    aviso = {"type": "payment", "data": {"id": "5050"}}
    primero = client.post("/webhooks/mercadopago", json=aviso).json()
    segundo = client.post("/webhooks/mercadopago", json=aviso).json()
    assert "repetido" not in primero
    assert segundo["repetido"] is True and segundo["licencia"] is False


@pytest.mark.parametrize("disfraz", ["0999", "999?x=1", "999/../999", "999 9", "-999", "٩٩٩"])
def test_webhook_rechaza_un_numero_de_pago_disfrazado(entorno, monkeypatch, disfraz):
    """El id va en la URL de MercadoPago y es la clave que evita emitir dos
    veces: escrito de otra forma, el mismo pago daba otra licencia."""
    app_mod, _licencias, _uso, _descargas = entorno
    monkeypatch.setenv("MP_ACCESS_TOKEN", "TEST-token")
    consultas = []
    monkeypatch.setattr(
        app_mod.requests, "get",
        lambda url, **k: consultas.append(url) or _RespuestaFalsaMP(True, {
            "status": "approved", "metadata": {"plan": "pro", "email": "compra@mail.com"}}))
    r = TestClient(app_mod.app).post(
        "/webhooks/mercadopago", json={"type": "payment", "data": {"id": disfraz}})
    assert r.status_code == 400
    assert consultas == [], "se consultó a MercadoPago con un id sin validar"


def test_webhook_ignora_el_pago_de_otro_producto(entorno, monkeypatch):
    """Por la misma cuenta se cobran otros productos con un plan «pro»."""
    app_mod, _licencias, _uso, _descargas = entorno
    monkeypatch.setenv("MP_ACCESS_TOKEN", "TEST-token")
    monkeypatch.setattr(
        app_mod.requests, "get",
        lambda *a, **k: _RespuestaFalsaMP(True, {
            "status": "approved",
            "metadata": {"plan": "pro", "producto": "otro", "email": "compra@mail.com"}}))
    r = TestClient(app_mod.app).post(
        "/webhooks/mercadopago", json={"type": "payment", "data": {"id": "4321"}})
    assert r.json() == {"ok": True, "ignorado": True}
            "status": "approved", "metadata": {"plan": "soporte_starter"}}))
    client = TestClient(app_mod.app)
    aviso = {"type": "payment", "data": {"id": "5050"}}
    primero = client.post("/webhooks/mercadopago", json=aviso).json()
    segundo = client.post("/webhooks/mercadopago", json=aviso).json()
    assert "repetido" not in primero
    assert segundo["repetido"] is True and segundo["licencia"] is False
