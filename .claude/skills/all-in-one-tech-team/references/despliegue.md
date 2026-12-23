# Despliegue — All-in-One Tech Team

Tres vías de instalación. El objetivo: cero pasos manuales más allá de correr un script o apretar
un botón.

## A. claude.ai / app (chat)

1. Descargar el paquete `all-in-one-tech-team.skill`.
2. Subirlo al chat → la tarjeta trae el botón **Save skill** → queda instalado en el perfil.
3. Verificar: en un chat nuevo, escribir "activá el all in one" — el skill debe cargar.

## B. Claude Code (automático, Linux/Mac)

```bash
bash scripts/install.sh
```

Qué hace: detecta `~/.claude/skills/` (la crea si no existe) → copia `SKILL.md`, `references/`,
`scripts/` y `assets/` (plantillas CI/CD) → valida que `SKILL.md` quedó legible → imprime OK con la ruta final. Es idempotente: re-correrlo
actualiza el skill en el lugar.

## C. Claude Code (automático, Windows)

```bat
scripts\install.bat
```

Mismo comportamiento que el .sh, usando `%USERPROFILE%\.claude\skills`.

## Verificación post-instalación (las 2 plataformas)

Correr estos 7 prompts y confirmar que dispara / no dispara:

1. "activá el all-in-one para este proyecto" → DEBE disparar.
2. "convertite en mi full tech team: código, tests y deploy" → DEBE disparar.
3. "armame el pipeline CI/CD para este repo" → DEBE disparar (módulo 18).
4. "armame el MVP desde cero con spec-driven y roadmap por fases" → DEBE disparar (módulo 19).
5. "armame un video en HTML del lanzamiento" → DEBE disparar (módulo 27).
6. "poné una escena 3D con three.js en la portada" → DEBE disparar (módulo 29).
7. "¿cuánto es 15% de 2.400?" → NO debe disparar.

Chequeo extra del módulo 19: `python ~/.claude/skills/all-in-one-tech-team/scripts/gsd_check.py --demo`
→ debe terminar en `AUTOTEST: OK` (solo librería estándar, sin dependencias).

Chequeo extra del módulo 18 (Claude Code): `python ~/.claude/skills/all-in-one-tech-team/scripts/cicd_check.py --demo`
→ debe terminar en `AUTOTEST: OK`. Requiere PyYAML; actionlint es opcional pero recomendado
(sin él, el gate queda PARCIAL).

## C1. Plugins de los módulos 27 y 28, y Three.js para el 29 (Claude Code)

La skill ya trae el texto de los dos packs. El plugin suma lo que no entra en ella (motor de audio y
estilos de HyperFrames, las 12 webs de AI Studio) y se actualiza solo. En la terminal, una vez por PC:

```bash
claude plugin marketplace add heygen-com/hyperframes
claude plugin install hyperframes@hyperframes
claude plugin marketplace add scrolltide/ai-studio-skill
claude plugin install ai-studio@scrolltide
```

Adentro de una sesión son los mismos comandos con `/plugin` en lugar de `claude plugin`.
Verificación: `claude plugin list` → los dos en `enabled`. Son de terceros: conviene mirar qué cambió
antes de actualizarlos.

Three.js no va en la PC sino en cada proyecto que lo use:
`node ~/.claude/skills/all-in-one-tech-team/scripts/instalar_3d.mjs <carpeta del frontend>`.

## C2. Lanzar con advisor Opus + sub-agentes Haiku (Claude Code)

```bash
bash ~/.claude/skills/all-in-one-tech-team/scripts/launch_tech_team.sh
# equivale a: CLAUDE_CODE_SUBAGENT_MODEL=haiku claude --advisor opus
```

Windows: `%USERPROFILE%\.claude\skills\all-in-one-tech-team\scripts\launch_tech_team.bat`.
Alias opcional en `~/.bashrc` / `~/.zshrc`:
`alias techteam='CLAUDE_CODE_SUBAGENT_MODEL=haiku claude --advisor opus'`.

Notas: `--subagents` no es un flag de Claude Code (falla con `unknown option`). Si `--advisor` no
es reconocido por la versión instalada, correr con `--beta` (setea
`CLAUDE_CODE_ENABLE_EXPERIMENTAL_ADVISOR_TOOL=true`) o actualizar Claude Code.
Verificación: `bash scripts/launch_tech_team.sh --demo` → `AUTOTEST: OK`, y
`bash scripts/launch_tech_team.sh --dry-run` imprime el comando exacto.

## D. Gate local pre-commit (opcional, ciclo Coder→QA→Executor)

Para que el linter + tests + `cicd_check.py` corran automáticamente antes de cada commit del
repo del usuario (no solo cuando Claude los corre a mano):

```bash
bash scripts/pre_commit_hook.sh --install   # instala en .git/hooks/pre-commit del repo actual
```

Verificación: `bash scripts/pre_commit_hook.sh --demo` → debe terminar en `AUTOTEST: OK` (repo
sano da VERDE, repo con lint roto y un test que falla da ROJO). Herramienta faltante (ruff/eslint/
lintr no instalados) queda como `OMITIDO`, no como éxito falso — instalarla con el comando que el
propio hook imprime.

## Actualización

Reemplazar la carpeta con la versión nueva y re-correr el script (o re-subir el `.skill`). El
`name` no cambia entre versiones para no duplicar la entrada.

## Desinstalación

- Claude Code: borrar `~/.claude/skills/all-in-one-tech-team/`.
- claude.ai: Settings → Capabilities/Skills → eliminar el skill.

## Registro en router maestro (si el usuario tiene uno)

Agregar la fila a la tabla de enrutamiento del router, con estas keywords sugeridas:

```
| `all-in-one-tech-team` | Equipo técnico completo (29 módulos: repo, QA, deploy, docs, data, infra, contenido viral, proyecciones ML, CI/CD, GSD spec-driven, 9 packs, web 3D) | "all in one", "tech team", "full tech team", "equipo técnico completo", "estrategia de video viral", "guion viral", "hook para mi video", "por qué no retiene", "scoreá el video", "proyectar", "backtest honesto", "CI/CD", "pipeline de CI", "GitHub Actions", "integración continua", "deploy automático", "GSD", "get shit done", "spec-driven", "context engineering", "context rot", "roadmap por fases", "MVP desde cero", "HyperFrames", "video en HTML", "animación con scroll", "three.js", "escena 3D", orquestar repo+tests+deploy, módulo suelto sin skill específico | Alta — generalista; deferir SIEMPRE al skill específico si existe (contenido de marca, UGC/growth, vault, forecasting, checklists de deploy) |
```
