#!/usr/bin/env python3
"""
gsd_check.py — Gate del módulo 19 (GSD: Spec-Driven Development + Context Engineering)
del skill all-in-one-tech-team.

Crea y audita la carpeta `.planning/` de un proyecto trabajado con el ciclo
discutir -> planificar -> ejecutar -> verificar (estilo GSD, de TÂCHES).

Qué audita:
  BLOQUEANTE  falta un archivo núcleo (PROJECT/REQUIREMENTS/ROADMAP/STATE), requisito v1 sin fase
              en el ROADMAP, requisito citado que no existe, plan con más de 3 tareas, tarea sin
              <name>/<files>/<action>/<verify>/<done> o con placeholders, XML de tarea inválido,
              dependencia a un plan inexistente, ciclo de dependencias, wave declarada menor que la
              que exigen sus dependencias, fase marcada [x] con planes sin SUMMARY
  MAYOR       STATE.md sin las secciones Posición/Decisiones/Bloqueos, plan sin requisitos
              asociados, archivo por encima del tope de contexto (context rot)
  MENOR       fase sin CONTEXT.md (se saltó "discutir"), fase cerrada sin VERIFICATION.md

Uso:
  python gsd_check.py --init RUTA --name "Mi proyecto"   # crea .planning/ con plantillas
  python gsd_check.py RUTA                                # audita RUTA/.planning (o RUTA si ya es .planning)
  python gsd_check.py RUTA --waves                        # imprime el orden de ejecución por waves
  python gsd_check.py RUTA --json                         # salida JSON
  python gsd_check.py --demo                              # autotest: proyecto sano VERDE + roto ROJO

Exit code: 0 = sin BLOQUEANTE/MAYOR · 1 = hay hallazgos BLOQUEANTE/MAYOR · 2 = error de uso.
Requiere: Python 3.8+ (solo librería estándar).
"""

import argparse
import json
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

# Topes de tamaño (bytes). Heurísticos: la idea de GSD es que cada archivo que se carga siempre
# quede chico para no degradar la calidad del contexto. Ajustables por proyecto.
TOPES_BYTES = {
    "PROJECT.md": 8_000,
    "STATE.md": 6_000,
    "REQUIREMENTS.md": 15_000,
    "ROADMAP.md": 12_000,
    "PLAN": 10_000,
}
MAX_TAREAS_POR_PLAN = 3
CAMPOS_TAREA = ("name", "files", "action", "verify", "done")
NUCLEO = ("PROJECT.md", "REQUIREMENTS.md", "ROADMAP.md", "STATE.md")
SECCIONES_STATE = ("Posición", "Decisiones", "Bloqueos")
RE_REQ = re.compile(r"\bREQ-\d{2,3}\b")
RE_PLACEHOLDER = re.compile(
    r"(\bTODO\b|\bTBD\b|<<[^>]*>>|tu c[oó]digo ac[aá]|completar despu[eé]s|\.\.\.\s*resto)",
    re.IGNORECASE,
)
RE_TAREA = re.compile(r"<task\b.*?</task>", re.DOTALL)
RE_PLAN_ID = re.compile(r"^(\d{2})-(\d{2})-PLAN\.md$")


# --------------------------------------------------------------------------------------------
# Plantillas (fuente única de verdad: --init las escribe en el proyecto)
# --------------------------------------------------------------------------------------------

def plantillas(nombre: str) -> dict:
    return {
        "PROJECT.md": f"""# {nombre}

## Visión
Qué problema resuelve, para quién y cómo se ve "terminado" en una frase.

## Restricciones
- Stack y versiones confirmadas en el entorno real:
- Datos / sistemas externos:
- Lo que NO se toca:

## Criterio de éxito del milestone
- Medible y verificable ejecutando algo.
""",
        "REQUIREMENTS.md": """# Requisitos

## v1 (este milestone)
- REQ-01: El usuario puede ver el listado principal con filtros.

## v2 (próximo milestone)
- REQ-02: Exportar el listado a Excel.

## Fuera de alcance
- Autenticación con SSO.
""",
        "ROADMAP.md": """# Roadmap

## Milestone v1

- [ ] Fase 01 — Listado con filtros (REQ-01)
""",
        "STATE.md": """# Estado

## Posición
Fase 01 — discutir. Próximo paso: escribir 01-CONTEXT.md.

## Decisiones
- (fecha) Decisión tomada y por qué.

## Bloqueos
- Ninguno.
""",
        "phases/01-listado/01-CONTEXT.md": """# Fase 01 — Contexto (decisiones bloqueadas)

## Zonas grises resueltas
- Formato de respuesta: tabla paginada de 50 filas.
- Vacío: mensaje "Sin resultados" con botón para limpiar filtros.

## Supuestos explícitos
- Versión de Python confirmada con `python --version`.
""",
        "phases/01-listado/01-01-PLAN.md": """---
fase: 01
plan: 01
wave: 1
depends_on: []
requisitos: [REQ-01]
---
# Plan 01-01 — Endpoint de listado

<task type="auto">
  <name>Crear función de filtrado</name>
  <files>src/listado.py, tests/test_listado.py</files>
  <action>Filtrar por estado y rango de fechas; lista vacía si no hay coincidencias.</action>
  <verify>pytest tests/test_listado.py -q termina con exit 0</verify>
  <done>3 tests (normal, vacío, extremo) en verde</done>
</task>
""",
    }


def init_proyecto(raiz: Path, nombre: str) -> Path:
    destino = raiz / ".planning"
    for rel, contenido in plantillas(nombre).items():
        ruta = destino / rel
        if ruta.exists():
            continue  # idempotente: nunca pisa trabajo existente
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(contenido, encoding="utf-8")
    return destino


# --------------------------------------------------------------------------------------------
# Parsing
# --------------------------------------------------------------------------------------------

def leer(ruta: Path) -> str:
    try:
        return ruta.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise RuntimeError(f"No se pudo leer {ruta}: {exc}") from exc


def frontmatter(texto: str) -> dict:
    """Frontmatter mínimo `clave: valor` / `clave: [a, b]` sin depender de PyYAML."""
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", texto, re.DOTALL)
    if not m:
        return {}
    datos = {}
    for linea in m.group(1).splitlines():
        if ":" not in linea:
            continue
        clave, valor = linea.split(":", 1)
        valor = valor.strip()
        if valor.startswith("[") and valor.endswith("]"):
            datos[clave.strip()] = [v.strip() for v in valor[1:-1].split(",") if v.strip()]
        else:
            datos[clave.strip()] = valor
    return datos


def requisitos_definidos(texto_req: str) -> tuple:
    """Devuelve (todos, solo_v1). La sección v1 va desde '## v1' hasta el próximo '## '."""
    todos = set()
    for linea in texto_req.splitlines():
        m = re.match(r"^\s*-\s*(REQ-\d{2,3})\s*:", linea)
        if m:
            todos.add(m.group(1))
    v1 = set()
    m = re.search(r"^##\s*v1.*?$(.*?)(?=^##\s)", texto_req + "\n## fin", re.MULTILINE | re.DOTALL)
    if m:
        v1 = {r for r in RE_REQ.findall(m.group(1)) if r in todos}
    return todos, v1


def fases_roadmap(texto_roadmap: str) -> dict:
    """{ '01': {'hecha': bool, 'reqs': set} } a partir de líneas '- [x] Fase 01 — ... (REQ-01)'."""
    fases = {}
    for linea in texto_roadmap.splitlines():
        m = re.match(r"^\s*-\s*\[( |x|X)\]\s*Fase\s+(\d{2})\b(.*)$", linea)
        if m:
            fases[m.group(2)] = {"hecha": m.group(1).lower() == "x",
                                 "reqs": set(RE_REQ.findall(m.group(3)))}
    return fases


def calcular_waves(planes: dict) -> tuple:
    """Niveles topológicos. Devuelve (nivel_por_plan, ciclo_detectado: list)."""
    nivel, visitando, ciclo = {}, set(), []

    def visitar(pid, pila):
        if pid in nivel:
            return nivel[pid]
        if pid in visitando:
            ciclo.extend(pila[pila.index(pid):])
            return 1
        visitando.add(pid)
        deps = [d for d in planes[pid]["depends_on"] if d in planes]
        n = 1 + max((visitar(d, pila + [d]) for d in deps), default=0)
        visitando.discard(pid)
        nivel[pid] = n
        return n

    for pid in sorted(planes):
        if not ciclo:
            visitar(pid, [pid])
    return nivel, ciclo


# --------------------------------------------------------------------------------------------
# Auditoría
# --------------------------------------------------------------------------------------------

def auditar(planning: Path) -> dict:
    hallazgos = []

    def h(sev, archivo, msg):
        hallazgos.append({"severidad": sev, "archivo": str(archivo), "mensaje": msg})

    for nombre in NUCLEO:
        if not (planning / nombre).is_file():
            h("BLOQUEANTE", nombre, "falta archivo núcleo (correr --init o crearlo)")
    if any(x["severidad"] == "BLOQUEANTE" for x in hallazgos):
        return {"hallazgos": hallazgos, "planes": {}, "waves": {}}

    txt_req = leer(planning / "REQUIREMENTS.md")
    txt_road = leer(planning / "ROADMAP.md")
    txt_state = leer(planning / "STATE.md")
    req_todos, req_v1 = requisitos_definidos(txt_req)
    fases = fases_roadmap(txt_road)

    if not req_todos:
        h("BLOQUEANTE", "REQUIREMENTS.md", "no hay requisitos con ID (formato '- REQ-01: ...')")
    if not fases:
        h("BLOQUEANTE", "ROADMAP.md", "no hay fases (formato '- [ ] Fase 01 — título (REQ-01)')")

    reqs_en_roadmap = set().union(*(f["reqs"] for f in fases.values())) if fases else set()
    for r in sorted(req_v1 - reqs_en_roadmap):
        h("BLOQUEANTE", "ROADMAP.md", f"{r} es v1 pero ninguna fase lo cubre (trazabilidad rota)")
    for r in sorted(reqs_en_roadmap - req_todos):
        h("BLOQUEANTE", "ROADMAP.md", f"{r} se cita pero no existe en REQUIREMENTS.md")

    for seccion in SECCIONES_STATE:
        if not re.search(rf"^##\s*{seccion}", txt_state, re.MULTILINE):
            h("MAYOR", "STATE.md", f"falta la sección '## {seccion}' (memoria entre sesiones)")

    for nombre, tope in TOPES_BYTES.items():
        ruta = planning / nombre
        if nombre != "PLAN" and ruta.is_file() and ruta.stat().st_size > tope:
            h("MAYOR", nombre, f"{ruta.stat().st_size} bytes > tope {tope}: resumir (context rot)")

    # ---- planes ----
    planes = {}
    for ruta in sorted(planning.glob("phases/*/*-PLAN.md")):
        m = RE_PLAN_ID.match(ruta.name)
        if not m:
            h("MAYOR", ruta.relative_to(planning), "nombre inválido (usar FF-NN-PLAN.md)")
            continue
        pid = f"{m.group(1)}-{m.group(2)}"
        texto = leer(ruta)
        fm = frontmatter(texto)
        rel = ruta.relative_to(planning)
        if ruta.stat().st_size > TOPES_BYTES["PLAN"]:
            h("MAYOR", rel, f"plan de {ruta.stat().st_size} bytes > tope {TOPES_BYTES['PLAN']}: partirlo")
        try:
            wave = int(fm.get("wave", "1"))
        except ValueError:
            h("BLOQUEANTE", rel, f"wave no numérica: {fm.get('wave')!r}")
            wave = 1
        deps = fm.get("depends_on", [])
        deps = deps if isinstance(deps, list) else [deps] if deps else []
        reqs = fm.get("requisitos", [])
        reqs = reqs if isinstance(reqs, list) else [reqs] if reqs else []
        planes[pid] = {"fase": m.group(1), "wave": wave, "depends_on": deps,
                       "ruta": ruta, "rel": rel}

        if not reqs:
            h("MAYOR", rel, "plan sin 'requisitos:' en el frontmatter (no se puede trazar)")
        for r in reqs:
            if r not in req_todos:
                h("BLOQUEANTE", rel, f"cita {r}, que no existe en REQUIREMENTS.md")

        bloques = RE_TAREA.findall(texto)
        if not bloques:
            h("BLOQUEANTE", rel, "no tiene ninguna <task>")
        if len(bloques) > MAX_TAREAS_POR_PLAN:
            h("BLOQUEANTE", rel, f"{len(bloques)} tareas > {MAX_TAREAS_POR_PLAN}: partir en "
                                 "planes más chicos (cada plan debe entrar en un contexto fresco)")
        for i, bloque in enumerate(bloques, 1):
            try:
                nodo = ET.fromstring(bloque)
            except ET.ParseError as exc:
                h("BLOQUEANTE", rel, f"tarea {i}: XML inválido ({exc}); escapar & < > en el texto")
                continue
            for campo in CAMPOS_TAREA:
                el = nodo.find(campo)
                valor = (el.text or "").strip() if el is not None else ""
                if not valor:
                    h("BLOQUEANTE", rel, f"tarea {i}: falta <{campo}> o está vacío")
                elif RE_PLACEHOLDER.search(valor):
                    h("BLOQUEANTE", rel, f"tarea {i}: <{campo}> tiene un placeholder: {valor[:60]!r}")

    for pid, p in planes.items():
        for d in p["depends_on"]:
            if d not in planes:
                h("BLOQUEANTE", p["rel"], f"depende de {d}, que no existe")

    nivel, ciclo = calcular_waves(planes)
    if ciclo:
        h("BLOQUEANTE", "phases/", "ciclo de dependencias: " + " -> ".join(ciclo))
    else:
        for pid, p in planes.items():
            if p["wave"] < nivel[pid]:
                h("BLOQUEANTE", p["rel"], f"wave {p['wave']} pero sus dependencias exigen wave "
                                          f">= {nivel[pid]}")

    # ---- fases ----
    for num, fase in sorted(fases.items()):
        dirs = sorted(planning.glob(f"phases/{num}-*"))
        if not dirs:
            if fase["hecha"]:
                h("BLOQUEANTE", "ROADMAP.md", f"fase {num} marcada [x] sin carpeta phases/{num}-*")
            continue
        carpeta = dirs[0]
        if not (carpeta / f"{num}-CONTEXT.md").is_file():
            h("MENOR", carpeta.relative_to(planning), "sin CONTEXT.md: se saltó 'discutir' "
                                                      "(el plan usará defaults, no tu visión)")
        if fase["hecha"]:
            for plan in sorted(carpeta.glob(f"{num}-*-PLAN.md")):
                resumen = plan.with_name(plan.name.replace("-PLAN.md", "-SUMMARY.md"))
                if not resumen.is_file():
                    h("BLOQUEANTE", plan.relative_to(planning),
                      "fase marcada [x] pero el plan no tiene SUMMARY.md (no hay evidencia)")
            if not (carpeta / f"{num}-VERIFICATION.md").is_file():
                h("MENOR", carpeta.relative_to(planning), "fase cerrada sin VERIFICATION.md")

    waves = {}
    if not ciclo:
        for pid in sorted(planes, key=lambda x: (planes[x]["wave"], x)):
            waves.setdefault(planes[pid]["wave"], []).append(pid)
    return {"hallazgos": hallazgos, "planes": planes, "waves": waves}


def resolver_planning(ruta: Path) -> Path:
    if ruta.name == ".planning":
        return ruta
    return ruta / ".planning"


def imprimir(resultado: dict, mostrar_waves: bool) -> int:
    hallazgos = resultado["hallazgos"]
    orden = {"BLOQUEANTE": 0, "MAYOR": 1, "MENOR": 2}
    for x in sorted(hallazgos, key=lambda x: (orden[x["severidad"]], x["archivo"])):
        print(f"[{x['severidad']:<10}] {x['archivo']}: {x['mensaje']}")
    if mostrar_waves and resultado["waves"]:
        print("\nOrden de ejecución:")
        for w, pids in sorted(resultado["waves"].items()):
            modo = "en paralelo" if len(pids) > 1 else "solo"
            print(f"  Wave {w} ({modo}): {', '.join(pids)}")
    bloquea = any(x["severidad"] in ("BLOQUEANTE", "MAYOR") for x in hallazgos)
    n_planes = len(resultado["planes"])
    if not hallazgos:
        print(f"\nRESULTADO: VERDE — 0 hallazgos ({n_planes} planes)")
    else:
        conteo = {s: sum(1 for x in hallazgos if x["severidad"] == s) for s in orden}
        estado = "ROJO" if bloquea else "VERDE con observaciones"
        print(f"\nRESULTADO: {estado} — {conteo['BLOQUEANTE']} bloqueantes, {conteo['MAYOR']} "
              f"mayores, {conteo['MENOR']} menores ({n_planes} planes)")
    return 1 if bloquea else 0


# --------------------------------------------------------------------------------------------
# Demo / autotest
# --------------------------------------------------------------------------------------------

def demo() -> int:
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        sano = Path(tmp) / "sano"
        planning = init_proyecto(sano, "Proyecto demo")
        fase = planning / "phases" / "01-listado"
        (fase / "01-02-PLAN.md").write_text(
            "---\nfase: 01\nplan: 02\nwave: 2\ndepends_on: [01-01]\nrequisitos: [REQ-01]\n---\n"
            "<task type=\"auto\">\n  <name>Vista del listado</name>\n  <files>src/vista.py</files>\n"
            "  <action>Renderizar tabla paginada de 50 filas.</action>\n"
            "  <verify>pytest tests/test_vista.py -q exit 0</verify>\n"
            "  <done>La vista muestra 50 filas y el mensaje de vacío</done>\n</task>\n",
            encoding="utf-8")
        print("DEMO sano — esperado: VERDE")
        r = auditar(planning)
        codigo = imprimir(r, mostrar_waves=True)
        ok &= codigo == 0 and r["waves"] == {1: ["01-01"], 2: ["01-02"]}

        roto = Path(tmp) / "roto"
        planning = init_proyecto(roto, "Proyecto roto")
        (planning / "REQUIREMENTS.md").write_text(
            "# Requisitos\n\n## v1\n- REQ-01: listado\n- REQ-03: exportar\n\n## Fuera de alcance\n- SSO\n",
            encoding="utf-8")
        (planning / "ROADMAP.md").write_text("# Roadmap\n\n- [x] Fase 01 — Listado (REQ-01, REQ-09)\n",
                                             encoding="utf-8")
        fase = planning / "phases" / "01-listado"
        tareas = "".join(
            f"<task type=\"auto\"><name>T{i}</name><files>a.py</files><action>hacer</action>"
            f"<verify>pytest</verify><done>ok</done></task>\n" for i in range(4))
        (fase / "01-02-PLAN.md").write_text(
            "---\nwave: 1\ndepends_on: [01-03]\nrequisitos: [REQ-01]\n---\n" + tareas, encoding="utf-8")
        (fase / "01-03-PLAN.md").write_text(
            "---\nwave: 1\ndepends_on: [01-02]\nrequisitos: [REQ-01]\n---\n"
            "<task><name>Algo</name><files>b.py</files><action>TODO implementar</action>"
            "<done>ok</done></task>\n", encoding="utf-8")
        print("\nDEMO roto — esperado: ROJO")
        r = auditar(planning)
        codigo = imprimir(r, mostrar_waves=False)
        mensajes = " | ".join(x["mensaje"] for x in r["hallazgos"])
        esperados = ["REQ-03 es v1", "REQ-09 se cita", "4 tareas", "falta <verify>",
                     "placeholder", "ciclo de dependencias", "no tiene SUMMARY"]
        faltan = [e for e in esperados if e not in mensajes]
        if faltan:
            print("No detectó:", faltan)
        ok &= codigo == 1 and not faltan
    print("\nAUTOTEST:", "OK" if ok else "FALLÓ")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Gate del módulo 19 (GSD) — audita .planning/")
    ap.add_argument("ruta", nargs="?", default=".", help="raíz del proyecto o carpeta .planning")
    ap.add_argument("--init", action="store_true", help="crear .planning/ con plantillas")
    ap.add_argument("--name", default="Proyecto", help="nombre del proyecto para --init")
    ap.add_argument("--waves", action="store_true", help="imprimir orden de ejecución por waves")
    ap.add_argument("--json", action="store_true", help="salida JSON")
    ap.add_argument("--demo", action="store_true", help="autotest")
    args = ap.parse_args()

    if args.demo:
        return demo()
    raiz = Path(args.ruta)
    if args.init:
        destino = init_proyecto(raiz, args.name)
        print(f"OK — .planning creado/completado en {destino} (no se pisó nada existente)")
        return 0
    planning = resolver_planning(raiz)
    if not planning.is_dir():
        print(f"ERROR: no existe {planning}. Crear con: python gsd_check.py {raiz} --init",
              file=sys.stderr)
        return 2
    try:
        resultado = auditar(planning)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if args.json:
        salida = {"hallazgos": resultado["hallazgos"], "waves": resultado["waves"]}
        print(json.dumps(salida, ensure_ascii=False, indent=2))
        return 1 if any(x["severidad"] in ("BLOQUEANTE", "MAYOR") for x in resultado["hallazgos"]) else 0
    return imprimir(resultado, args.waves)


if __name__ == "__main__":
    sys.exit(main())
