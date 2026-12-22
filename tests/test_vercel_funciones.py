# © 2026 Martín Viera. Todos los derechos reservados.

"""Qué termina desplegado como función serverless en Vercel.

Vercel convierte en función CADA `.js` de `api/` que no empiece con `_`, y eso
incluye los tests. Hasta diciembre 2026 los cinco `api/*.test.js` se
desplegaban como endpoints públicos (`/api/checkout.test`, ...), y además
contaban para el tope de 12 funciones por deploy del plan Hobby: 6 endpoints
reales + 5 tests = 11, así que el próximo endpoint (o el próximo test) hacía
fallar el deploy con `exceeded_serverless_functions_per_deployment`, como
pasó con un preview de diciembre 2026 que llegó a 14.

Los tests corren en CI (`npm test`), no en producción: se excluyen en
`.vercelignore`.
"""
import fnmatch
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOPE_HOBBY = 12


def _ignorados() -> list[str]:
    with open(os.path.join(ROOT, ".vercelignore"), encoding="utf-8") as f:
        return [x.strip() for x in f if x.strip() and not x.lstrip().startswith("#")]


def _se_despliega(rel: str) -> bool:
    return not any(fnmatch.fnmatch(rel, patron) or rel.startswith(patron.rstrip("/") + "/")
                   for patron in _ignorados())


def _funciones() -> list[str]:
    return sorted(f"api/{n}" for n in os.listdir(os.path.join(ROOT, "api"))
                  if n.endswith(".js") and not n.startswith("_")
                  and _se_despliega(f"api/{n}"))


def test_los_tests_de_node_no_se_despliegan_como_endpoints():
    publicados = [f for f in _funciones() if f.endswith(".test.js")]
    assert not publicados, f"tests publicados como funciones serverless: {publicados}"


def test_las_funciones_entran_en_el_tope_del_plan_hobby():
    funciones = _funciones()
    assert len(funciones) <= TOPE_HOBBY, (
        f"{len(funciones)} funciones serverless (tope Hobby: {TOPE_HOBBY}): {funciones}")


def test_los_endpoints_reales_siguen_desplegandose():
    # Que la exclusión de tests no se lleve puesto un endpoint de verdad.
    for endpoint in ("api/checkout.js", "api/copiloto.js", "api/monitor.js",
                     "api/solicitar-demo.js", "api/verify-payment.js",
                     "api/webhook-mercadopago.js"):
        assert endpoint in _funciones(), f"{endpoint} quedó fuera del deploy"
