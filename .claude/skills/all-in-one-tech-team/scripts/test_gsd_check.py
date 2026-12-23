"""Tests de gsd_check.py — correr con: pytest scripts/test_gsd_check.py -q"""

import importlib.util
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location("gsd_check", Path(__file__).with_name("gsd_check.py"))
gsd = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(gsd)


def _mensajes(resultado):
    return " | ".join(x["mensaje"] for x in resultado["hallazgos"])


def test_normal_proyecto_recien_creado_queda_verde(tmp_path):
    planning = gsd.init_proyecto(tmp_path, "Normal")
    r = gsd.auditar(planning)
    assert r["hallazgos"] == []
    assert r["waves"] == {1: ["01-01"]}


def test_init_es_idempotente_y_no_pisa(tmp_path):
    planning = gsd.init_proyecto(tmp_path, "Normal")
    (planning / "PROJECT.md").write_text("# Mío\n", encoding="utf-8")
    gsd.init_proyecto(tmp_path, "Otro")
    assert (planning / "PROJECT.md").read_text(encoding="utf-8") == "# Mío\n"


def test_vacio_carpeta_sin_archivos_nucleo(tmp_path):
    planning = tmp_path / ".planning"
    planning.mkdir()
    r = gsd.auditar(planning)
    bloqueantes = [x for x in r["hallazgos"] if x["severidad"] == "BLOQUEANTE"]
    assert len(bloqueantes) == 4  # PROJECT, REQUIREMENTS, ROADMAP, STATE


def test_vacio_requisitos_sin_ids(tmp_path):
    planning = gsd.init_proyecto(tmp_path, "X")
    (planning / "REQUIREMENTS.md").write_text("# Requisitos\n\n## v1\n- listado\n", encoding="utf-8")
    assert "no hay requisitos con ID" in _mensajes(gsd.auditar(planning))


def test_extremo_wave_menor_a_la_exigida(tmp_path):
    planning = gsd.init_proyecto(tmp_path, "X")
    (planning / "phases/01-listado/01-02-PLAN.md").write_text(
        "---\nwave: 1\ndepends_on: [01-01]\nrequisitos: [REQ-01]\n---\n"
        "<task><name>a</name><files>a.py</files><action>b</action><verify>c</verify>"
        "<done>d</done></task>\n", encoding="utf-8")
    assert "exigen wave >= 2" in _mensajes(gsd.auditar(planning))


def test_extremo_xml_invalido_y_tope_de_tamano(tmp_path):
    planning = gsd.init_proyecto(tmp_path, "X")
    (planning / "phases/01-listado/01-01-PLAN.md").write_text(
        "---\nwave: 1\nrequisitos: [REQ-01]\n---\n"
        "<task><name>a & b</name><files>a.py</files><action>x</action><verify>y</verify>"
        "<done>z</done></task>\n", encoding="utf-8")
    (planning / "STATE.md").write_text(
        "# Estado\n## Posición\n## Decisiones\n## Bloqueos\n" + "x" * 7000, encoding="utf-8")
    mensajes = _mensajes(gsd.auditar(planning))
    assert "XML inválido" in mensajes
    assert "context rot" in mensajes


def test_extremo_dependencia_inexistente(tmp_path):
    planning = gsd.init_proyecto(tmp_path, "X")
    ruta = planning / "phases/01-listado/01-01-PLAN.md"
    ruta.write_text(ruta.read_text(encoding="utf-8").replace("depends_on: []",
                                                             "depends_on: [09-09]"),
                    encoding="utf-8")
    assert "depende de 09-09, que no existe" in _mensajes(gsd.auditar(planning))
