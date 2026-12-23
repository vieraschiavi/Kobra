"""Arma los packs de terceros (módulos 20 a 28) dentro de la skill all-in-one-tech-team.

claude.ai guarda una skill de hasta 200 archivos y sin .zip adentro, y los 9 packs traen más de
mil. Por eso cada pack queda así:

- references/packs/<pack>/tomo-N.md: el texto de las sub-skills (su SKILL.md y cada .md, uno
  detrás de otro), varias por tomo, cada una con su índice de líneas. Los enlaces entre .md pasan
  a anclas (en el mismo tomo o en otro).
- assets/packs/<pack>/...: los scripts y datos que las sub-skills corren, en su ruta original.
  Lo que no entra (fuentes, tests, evals, CLIs de terceros) se baja del repo fijado en PROCEDENCIA.

Uso: python3 -I armar_packs.py <carpeta_de_la_skill> [carpeta_de_origen]

La carpeta de origen (por defecto ./origen, o PACKS_ORIGEN) tiene los repos así:
superpowers/superpowers-main, skills/skills-main, marketing/marketingskills-main,
uiux/ui-ux-pro-max-skill-main, gh/graphify-8, gh/rea-main, gh/dify-main, gh/hyperframes-main y
gh/ai-studio-skill-main.
"""
import fnmatch
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

import yaml

Z = Path(sys.argv[2] if len(sys.argv) > 2 else os.environ.get("PACKS_ORIGEN", "origen"))
if __name__ == "__main__" and not (Z / "gh").is_dir():
    sys.exit(f"No encuentro los repos en {Z.resolve()}: pasá la carpeta de origen (ver la ayuda arriba).")

IGNORAR = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "node_modules", ".pytest_cache", ".coverage")
LIMITE_ARCHIVOS = 200  # lo que claude.ai acepta en una skill guardada
TOMO_MAX = 650_000  # bytes de texto por tomo: se lee por partes con el índice de líneas

# Scripts y datos que NO van en assets/ (se bajan del repo fijado si hacen falta), con el motivo.
SIN_ASSETS = [
    ("*/agents/*.yaml", "metadatos de Codex/OpenAI de cada skill"),
    ("*/evals/*", "casos de evaluación del autor"),
    ("*/tests/*", "tests del autor"),
    ("*.ttf", "fuentes tipográficas"),
    ("*/canvas-fonts/*", "licencias de las fuentes"),
    ("tools/clis/*", "CLIs de terceros del pack Marketing"),
    ("skills/conversion-tracking/assets/*", "recetas y snippets de GTM del pack Marketing"),
    ("*.test.mjs", "tests del autor"),
    ("skills/hyperframes/assets/*", "muestras HTML y fuentes de los estilos de HyperFrames (vienen con su plugin)"),
    ("skills/media-use/*", "motor de audio, efectos y LUT de HyperFrames (viene con su plugin)"),
    ("skills/remotion-to-hyperframes/assets/*", "proyectos de prueba del autor"),
]

# Textos .md que NO se copian al tomo, con el motivo (el resto de cada sub-skill sí va entero).
SIN_TEXTO = [
    ("skills/scrolltide-ai-studio/library/[!I]*.md",
     "las 12 webs completas de AI Studio: su licencia deja usarlas pero no redistribuirlas (vienen con su plugin)"),
]

# pack -> (nombre, (repo, commit fijado), licencias, [(carpeta de origen, destino, es_carpeta_de_skills, grupo)])
# El destino es la ruta en el repo: así las rutas relativas entre sub-skills y apoyos siguen andando.
PACKS = {
    "superpowers": (
        "Superpowers (Jesse Vincent)",
        ("obra/superpowers", "22f0b463e7a5e579904dd6211a520321035526f7"),
        [Z / "superpowers/superpowers-main/LICENSE"],
        [(Z / "superpowers/superpowers-main/skills", "skills", True, "")],
    ),
    "matt-pocock": (
        "Skills de Matt Pocock",
        ("mattpocock/skills", "de544d8daf3a6da0c6e55fee8b0c136bef0b1b8e"),
        [Z / "skills/skills-main/LICENSE"],
        [
            (Z / "skills/skills-main/skills/engineering", "skills/engineering", True, "ingeniería"),
            (Z / "skills/skills-main/skills/productivity", "skills/productivity", True, "productividad"),
            (Z / "skills/skills-main/skills/misc", "skills/misc", True, "varios"),
            (Z / "skills/skills-main/skills/in-progress", "skills/in-progress", True, "en desarrollo (el autor no las cerró)"),
        ],
    ),
    "marketing": (
        "Marketing Skills (Corey Haines)",
        ("coreyhaines31/marketingskills", "e3c5fbbd53ff1d45fd9e868025a78f23064383e3"),
        [Z / "marketing/marketingskills-main/LICENSE"],
        [(Z / "marketing/marketingskills-main/skills", "skills", True, "")],
    ),
    "ui-ux-pro-max": (
        "UI UX Pro Max (Next Level Builder)",
        ("nextlevelbuilder/ui-ux-pro-max-skill", "95b29e8302d486bb41278b3e0d3602637d7e059a"),
        [Z / "uiux/ui-ux-pro-max-skill-main/LICENSE"],
        [(Z / "uiux/ui-ux-pro-max-skill-main/.claude/skills", ".claude/skills", True, "")],
    ),
    "graphify": (
        "Graphify (Graphify Labs)",
        ("Graphify-Labs/graphify", "10e7522ede1b4ddd1421bdc6c710988dfe9bc35a"),
        [Z / "gh/graphify-8/LICENSE", Z / "gh/graphify-8/LICENSE-MIT"],
        [(Z / "gh/graphify-8/skills/graphify", "skills/graphify", False, "")],
    ),
    "rea": (
        "REA · Reverse Engineer Anything (morluto)",
        ("morluto/rea", "8cee5a4039af2d731f62e3ad4708624fd35d35b7"),
        [Z / "gh/rea-main/LICENSE"],
        [
            (Z / "gh/rea-main/.agents/skills/reverse-engineer-anything", ".agents/skills/reverse-engineer-anything", False, ""),
            *[(p, f".agents/skills/{p.name}", False, "para desarrollar el propio REA")
              for p in sorted((Z / "gh/rea-main/.agents/skills").glob("rea-*"))],
        ],
    ),
    "dify": (
        "Dify (LangGenius)",
        ("langgenius/dify", "a281f3aef71b5b93e048b142183a73f128054d63"),
        [Z / "gh/dify-main/LICENSE"],
        [
            (Z / "gh/dify-main/skills/difyctl", "skills/difyctl", False, ""),
            *[(p, f".agents/skills/{p.name}", False, "para desarrollar el propio Dify")
              for p in sorted((Z / "gh/dify-main/.agents/skills").iterdir()) if p.is_dir()],
        ],
    ),
    "hyperframes": (
        "HyperFrames (HeyGen)",
        ("heygen-com/hyperframes", "c0a47f10f427f87c9b08ce7f035fbf15b81329e5"),
        [Z / "gh/hyperframes-main/LICENSE"],
        [(Z / "gh/hyperframes-main/skills", "skills", True, "")],
    ),
    "ai-studio": (
        "AI Studio (Scrolltide)",
        ("scrolltide/ai-studio-skill", "c8c10b236cb6be5ad3bb30e31b51bfe521ad23a8"),
        [Z / "gh/ai-studio-skill-main/LICENSE"],
        [(Z / "gh/ai-studio-skill-main/skills", "skills", True, "")],
    ),
}

ORIGEN_ZIP = {
    "superpowers": "superpowers-main.zip: igual al commit",
    "matt-pocock": "skills-main.zip: igual al commit",
    "marketing": "marketingskills-main.zip: igual al commit",
    "ui-ux-pro-max": "ui-ux-pro-max-skill-main.zip: igual al commit",
    "graphify": "graphify-8.zip: más de 10 MB, el conector no lo baja; rama v8 de GitHub",
    "rea": "rea-main.zip: más de 10 MB, el conector no lo baja; main de GitHub",
    "dify": "dify-main.zip: más de 10 MB, el conector no lo baja; main de GitHub",
    "hyperframes": "— (directo de GitHub, plugin 0.10.64)",
    "ai-studio": "— (directo de GitHub, plugin 1.1.0)",
}

# Material de apoyo que no es una sub-skill pero que las sub-skills enlazan.
EXTRAS = {
    "marketing": [(Z / "marketing/marketingskills-main/tools", "tools", "_herramientas",
                   "Herramientas del pack Marketing: registro y guía de cada integración (API, MCP, CLI)")],
}

ENLACE = re.compile(r"(\]\(\s*<?|^\[[^\]]+\]:\s*)([^)\s>#]+\.md)(#[^)\s>]*)?", re.MULTILINE)


def frontmatter(texto):
    m = re.match(r"^---\s*\n(.*?)\n---", texto, re.DOTALL)
    if not m:
        return {}
    try:
        datos = yaml.safe_load(m.group(1))
    except yaml.YAMLError:
        return {}
    return datos if isinstance(datos, dict) else {}


def slug(texto):
    return re.sub(r"[^a-z0-9]+", "-", texto.lower()).strip("-")


def ancla(nombre, rel):
    return f"sk-{slug(nombre)}--{slug(rel)}"


class Seccion:
    """Una sub-skill (o un apoyo) dentro de un tomo: encabezado, índice de partes y partes."""

    def __init__(self, pack, nombre, grupo, carpeta, ruta_repo, titulo=None):
        self.pack, self.nombre, self.grupo = pack, nombre, grupo
        self.carpeta, self.ruta_repo, self.titulo = carpeta, ruta_repo, titulo
        primeros = [carpeta / n for n in ("SKILL.md", "REGISTRY.md", "README.md") if (carpeta / n).is_file()]
        todos = primeros + sorted(p for p in carpeta.rglob("*.md") if p not in primeros)
        raiz = carpeta.as_posix()[: -len(ruta_repo)]
        self.sin_texto = [p.relative_to(carpeta).as_posix() for p in todos
                          if motivo_de(SIN_TEXTO, p.as_posix()[len(raiz):])]
        self.mds = [p for p in todos if p.relative_to(carpeta).as_posix() not in self.sin_texto]
        datos = frontmatter(self.mds[0].read_text(encoding="utf-8")) if titulo is None else {}
        self.desc = " ".join(str(datos.get("description") or "").split()).replace("|", "/")
        self.tomo = None
        self.linea = 0
        self.partes = []
        self.assets, self.faltan = [], []

    def tamano(self):
        return sum(p.stat().st_size for p in self.mds)

    def armar(self, destinos):
        self.partes = []
        for md in self.mds:
            rel = md.relative_to(self.carpeta).as_posix()
            texto = reenlazar(md.read_text(encoding="utf-8", errors="replace"), md, self, destinos)
            self.partes.append((rel, [f'<a id="{ancla(self.nombre, rel)}"></a>', f"### ═══ {self.nombre} · {rel} ═══", ""]
                                + texto.rstrip("\n").split("\n") + [""]))

    def cabecera(self):
        que = "sub-skill" if self.titulo is None else "apoyo de las sub-skills"
        lineas = [f'<a id="sk-{slug(self.nombre)}"></a>', f"## ▓ {self.pack} / {self.nombre} ({que})", ""]
        if self.titulo:
            lineas += [self.titulo, ""]
        lineas += [f"Grupo: {self.grupo or '—'}. En el repo: `{self.ruta_repo}`."]
        if self.assets:
            lineas += [(f"Scripts y datos en la skill: `assets/packs/{self.pack}/{self.ruta_repo}/` "
                        f"({len(self.assets)} archivos). Las rutas relativas del texto se resuelven desde ahí.")]
        if self.faltan:
            lineas += ["No vienen en la skill (se bajan del repo fijado, ver `PROCEDENCIA.md`): "
                       + ", ".join(f"`{f}`" for f in self.faltan) + "."]
        return lineas + ["", "| Parte | Línea |", "|---|---|"]

    def lineas(self, inicio):
        """Renderiza la sección sabiendo en qué línea (1-based) del tomo empieza."""
        cab = self.cabecera()
        n = inicio + len(cab) + len(self.partes) + 1
        toc = []
        for rel, ls in self.partes:
            toc.append(f"| [{rel}](#{ancla(self.nombre, rel)}) | {n} |")
            n += len(ls)
        return cab + toc + [""] + [x for _, ls in self.partes for x in ls]


def reenlazar(texto, md, seccion, destinos):
    """Un enlace a un .md de una sub-skill del paquete → su ancla (en el mismo tomo o en otro)."""
    def cambiar(m):
        objetivo = (md.parent / m.group(2)).resolve()
        for raiz, otra in destinos.items():
            try:
                rel = objetivo.relative_to(raiz).as_posix()
            except ValueError:
                continue
            if not objetivo.is_file():
                return m.group(0)
            if otra.tomo == seccion.tomo and otra.pack == seccion.pack:
                archivo = ""
            elif otra.pack == seccion.pack:
                archivo = otra.tomo
            else:
                archivo = f"../{otra.pack}/{otra.tomo}"
            return m.group(1) + archivo + "#" + ancla(otra.nombre, rel)
        return m.group(0)

    return ENLACE.sub(cambiar, texto)


def motivo_de(reglas, rel_pack):
    for patron, motivo in reglas:
        if fnmatch.fnmatch(rel_pack, patron) or fnmatch.fnmatch(rel_pack, "*/" + patron):
            return motivo
    return None


def preparar(tmp):
    """Copia cada sub-skill y apoyo a tmp/<pack>/<ruta del repo>; devuelve las secciones."""
    secciones = []
    for clave, (_, _, licencias_pack, fuentes) in PACKS.items():
        pack = tmp / clave
        pack.mkdir(parents=True)
        for lic in licencias_pack:
            shutil.copy2(lic, pack / lic.name)
        for origen, destino, es_carpeta, grupo in fuentes:
            subs = sorted(p for p in origen.iterdir() if (p / "SKILL.md").is_file()) if es_carpeta else [origen]
            for sub in subs:
                dest = pack / destino / sub.name if es_carpeta else pack / destino
                shutil.copytree(sub, dest, ignore=IGNORAR, symlinks=False)
                nombre = str(frontmatter((dest / "SKILL.md").read_text(encoding="utf-8")).get("name") or dest.name)
                secciones.append(Seccion(clave, nombre, grupo, dest, dest.relative_to(pack).as_posix()))
        for origen, destino, archivo, titulo in EXTRAS.get(clave, []):
            dest = pack / destino
            shutil.copytree(origen, dest, ignore=IGNORAR, symlinks=False)
            secciones.append(Seccion(clave, archivo, "apoyo", dest, destino, titulo))
    return secciones


def repartir(secciones):
    """Asigna tomos por pack, en orden, sin pasar TOMO_MAX (una sección grande va sola)."""
    for clave in PACKS:
        n, acumulado = 1, 0
        for s in (x for x in secciones if x.pack == clave):
            if acumulado and acumulado + s.tamano() > TOMO_MAX:
                n, acumulado = n + 1, 0
            s.tomo = f"tomo-{n}.md"
            acumulado += s.tamano()


def copiar_assets(secciones, tmp, assets):
    for s in secciones:
        faltan = []
        for f in sorted(s.carpeta.rglob("*")):
            if not f.is_file() or f.suffix == ".md":
                continue
            rel_pack = f.relative_to(tmp / s.pack).as_posix()
            rel_sub = f.relative_to(s.carpeta).as_posix()
            if motivo_de(SIN_ASSETS, rel_pack):
                faltan.append(rel_sub)
                continue
            dest = assets / s.pack / rel_pack
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest)
            s.assets.append(rel_sub)
        # Agrupa lo que falta por carpeta, para no listar 50 archivos sueltos.
        s.faltan = sorted({x.rsplit("/", 1)[0] + "/" if "/" in x else x for x in faltan}) + s.sin_texto


def escribir_tomos(secciones, base):
    for clave in PACKS:
        tomos = sorted({s.tomo for s in secciones if s.pack == clave}, key=lambda t: int(t[5:-3]))
        for tomo in tomos:
            parte = [s for s in secciones if s.pack == clave and s.tomo == tomo]
            cab = [f"# Pack {clave} — {PACKS[clave][0]} · {tomo[:-3].replace('-', ' ')} de {len(tomos)}", "",
                   "Texto de terceros, sin cambios salvo el destino de los enlaces entre `.md` (ahora anclas).",
                   "Se lee solo la sección que hace falta: la tabla dice en qué línea empieza cada una.", "",
                   "| Sección | Línea |", "|---|---|"]
            inicio = len(cab) + len(parte) + 2
            filas, cuerpo = [], []
            for s in parte:
                filas.append(f"| [{s.nombre}](#sk-{slug(s.nombre)}) | {inicio} |")
                s.linea = inicio
                ls = s.lineas(inicio)
                cuerpo += ls
                inicio += len(ls)
            dest = base / clave / tomo
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text("\n".join(cab + filas + [""] + cuerpo) + "\n", encoding="utf-8")


def licencias(base, tmp):
    lineas = ["# Licencias de los packs de terceros", "",
              "Texto completo de cada licencia, tal como viene en el repo.", ""]
    for clave, (nombre, _, lics, _) in PACKS.items():
        for lic in lics:
            lineas += [f"## {nombre} — `{lic.name}`", "", "```text",
                       (tmp / clave / lic.name).read_text(encoding="utf-8").rstrip("\n"), "```", ""]
    (base / "LICENCIAS.md").write_text("\n".join(lineas), encoding="utf-8")


def indice(base, secciones):
    lineas = [
        "# Índice de los packs (módulos 20 a 28)",
        "",
        "Una fila por sub-skill, con su descripción original, el tomo y la línea donde empieza. Se lee",
        "SOLO esa sección (Read con offset en esa línea). Rutas relativas a `references/packs/`.",
    ]
    actual = None
    for s in secciones:
        if s.titulo:
            continue
        if s.pack != actual:
            actual = s.pack
            lineas += ["", f"## {s.pack} — {PACKS[s.pack][0]}", "",
                       "| Sub-skill | Grupo | Para qué (descripción original) | Dónde |", "|---|---|---|---|"]
        desc = s.desc
        if len(desc) > 240:
            desc = desc[:237].rstrip() + "…"
        lineas.append(f"| {s.nombre} | {s.grupo or '—'} | {desc} | `{s.pack}/{s.tomo}` línea {s.linea} |")
    extras = [s for s in secciones if s.titulo]
    if extras:
        lineas += ["", "## Apoyo (no son sub-skills: las sub-skills lo enlazan)", ""]
        lineas += [f"- `{s.pack}/{s.tomo}` línea {s.linea} — {s.titulo}." for s in extras]
    (base / "INDICE.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def procedencia(base, secciones):
    lineas = [
        "# Procedencia de los packs",
        "",
        "Agregados el 10-dic-2026 a pedido del usuario («usar todas estas skills y agregarlas bajo el ala",
        "de la skill de ALL IN ONE»); HyperFrames y AI Studio, el 23-dic-2026. Son de terceros y su contenido no se cambió. claude.ai guarda una",
        f"skill de hasta {LIMITE_ARCHIVOS} archivos y sin .zip adentro, y los packs traen más de mil, así que:",
        "",
        "- El texto de cada sub-skill (su `SKILL.md` y cada `.md`) va en `references/packs/<pack>/tomo-N.md`,",
        "  con un índice de líneas. Lo único que cambia son los destinos de los enlaces entre `.md`: ahora",
        "  son anclas al lugar del tomo donde quedó ese texto.",
        "- Los scripts y datos que las sub-skills corren van en `assets/packs/<pack>/`, con la misma ruta",
        "  que en el repo.",
        "- No vienen (se bajan del repo, en el commit fijado, a una carpeta de trabajo si hacen falta):",
        *[f"  {motivo} (`{patron}`);" for patron, motivo in SIN_ASSETS + SIN_TEXTO],
        "  y los enlaces a documentos del repo que no son de una sub-skill (`docs/`, `CONTRIBUTING.md`).",
        "",
        "Para bajar un repo en su commit fijado (con permiso del usuario y en una carpeta de trabajo):",
        "",
        "```bash",
        "git init <carpeta> && cd <carpeta> && git remote add origin https://github.com/<repo>",
        "git fetch --depth 1 origin <commit> && git checkout FETCH_HEAD",
        "```",
        "",
        "| Pack | Sub-skills | Repo · commit fijado | Zip de origen | En la skill |",
        "|---|---|---|---|---|",
    ]
    for clave, (nombre, (repo, commit), _, _) in PACKS.items():
        n = sum(1 for s in secciones if s.pack == clave and not s.titulo)
        tomos = len({s.tomo for s in secciones if s.pack == clave})
        a = sum(len(s.assets) for s in secciones if s.pack == clave)
        lineas.append(f"| {nombre} | {n} | `{repo}` · `{commit}` | {ORIGEN_ZIP[clave]} | {tomos} tomo(s), {a} scripts/datos |")
    lineas += [
        "",
        "Licencias completas: `LICENCIAS.md`.",
        "",
        "## Qué quedó afuera y por qué",
        "",
        "- Matt Pocock: `skills/deprecated/` (el autor las dio de baja) y `.out-of-scope/`.",
        "- UI UX Pro Max: `cli/assets/skills/` (copia de las mismas skills para el instalador), la galería, las capturas y los proyectos de ejemplo.",
        "- Dify: `e2e/fixtures/.../SKILL.md` (material de prueba de sus tests, no es una skill) y el resto del repo (la plataforma).",
        "- REA: la copia de `.cursor-plugin/skills/reverse-engineer-anything` (es la misma skill) y el resto del repo (el motor).",
        "- Marketing: su carpeta `tools/` entra como apoyo (sección `_herramientas`) porque las sub-skills la",
        "  enlazan. El registro marca «Verified Partners» que pagan al autor: son opciones, no recomendaciones.",
        "- HyperFrames: `skills/community/` (el autor las baja a pedido) y el resto del repo (el motor, que corre por npm).",
        "- AI Studio: las 12 webs de `library/` (queda su `INDEX.md`); están completas en el plugin instalado.",
        "- Graphify, REA y Dify traen su paquete, servidor o CLI aparte (`graphifyy` en PyPI, `rea-agents` en npm, `difyctl`): la sub-skill dice cómo; no se instala nada solo.",
        "",
        "## Cómo actualizar",
        "",
        "Bajar los repos, dejarlos como dice la ayuda de `scripts/armar_packs.py`, cambiar los commits de",
        "`PACKS` y correr `python3 -I scripts/armar_packs.py <carpeta de la skill> <carpeta de origen>`:",
        "rearma tomos, scripts y datos, índice, licencias y esta procedencia, y frena si la skill pasa de",
        f"{LIMITE_ARCHIVOS} archivos o si queda un .zip adentro.",
    ]
    (base / "PROCEDENCIA.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(skill):
    base = skill / "references/packs"
    assets = skill / "assets/packs"
    for d in (base, assets):
        if d.exists():
            shutil.rmtree(d)
    base.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        secciones = preparar(tmp)
        repartir(secciones)
        destinos = {s.carpeta.resolve(): s for s in secciones}
        for s in secciones:
            s.armar(destinos)
        copiar_assets(secciones, tmp, assets)
        escribir_tomos(secciones, base)
        licencias(base, tmp)
    indice(base, secciones)
    procedencia(base, secciones)
    return secciones


if __name__ == "__main__":
    destino = Path(sys.argv[1])
    secciones = main(destino)
    archivos = [p for p in destino.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    print(f"{sum(1 for s in secciones if not s.titulo)} sub-skills en {len(PACKS)} packs; {len(archivos)} archivos en la skill")
    for c in PACKS:
        ss = [s for s in secciones if s.pack == c]
        print(f"  {c}: {sum(1 for s in ss if not s.titulo)} sub-skills, {len({s.tomo for s in ss})} tomo(s), "
              f"{sum(len(s.assets) for s in ss)} scripts/datos")
    zips = [p for p in archivos if p.suffix.lower() in (".zip", ".skill")]
    if zips:
        sys.exit(f"Quedaron archivos comprimidos en la skill: {zips}")
    if len(archivos) > LIMITE_ARCHIVOS:
        sys.exit(f"La skill tiene {len(archivos)} archivos: claude.ai guarda hasta {LIMITE_ARCHIVOS}.")
