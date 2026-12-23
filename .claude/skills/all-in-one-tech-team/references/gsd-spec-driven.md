# Módulo 19 — GSD: Spec-Driven Development + Context Engineering

Adaptación del framework **GSD (Get Shit Done)** de TÂCHES (MIT, `npx get-shit-done-cc`) al
skill. GSD ataca el **context rot**: la caída de calidad que aparece a medida que se llena la
ventana de contexto. Su respuesta tiene dos patas:

1. **Spec-driven:** nada se codea sin spec escrita (requisitos con ID → roadmap por fases →
   decisiones de la fase → planes atómicos con verificación incorporada).
2. **Context engineering:** cada pieza de trabajo arranca con un contexto chico, fresco y
   curado (archivos `.planning/` acotados), en vez de arrastrar una conversación larga.

Este módulo no reemplaza al ciclo Coder→QA→Executor: le da **la entrada** (qué construir, con
qué criterio de "terminado") y **la memoria** (dónde quedó, qué se decidió).

---

## 1. ¿Modo Rápido o Modo Spec? (decidir antes de tocar nada)

| Señal en el pedido | Modo |
|---|---|
| Un cambio acotado: 1 archivo, 1 bug, 1 query, < ~1 hora de trabajo | **Rápido** — un plan de 1-3 tareas en XML, sin roadmap. Mismas garantías: `<verify>` corrido y commit atómico |
| Proyecto nuevo, varias funcionalidades, va a durar más de una sesión, o el usuario dice "proyecto", "app", "sistema", "MVP", "desde cero" | **Spec** — ciclo completo con `.planning/` |
| Código existente grande al que se le agrega algo | **Spec brownfield** — primero mapear el código (paso 2.0) |

Si hay duda, preguntar con una sola línea. Nunca arrancar un Modo Spec sin que el usuario apruebe
el roadmap.

---

## 2. Artefactos de `.planning/` (la memoria del proyecto)

Crear con `python scripts/gsd_check.py RUTA --init --name "Proyecto"` (idempotente: nunca pisa).

| Archivo | Qué guarda | Se carga | Tope orientativo |
|---|---|---|---|
| `PROJECT.md` | Visión, restricciones, stack confirmado, criterio de éxito del milestone | Siempre | ~8 KB |
| `REQUIREMENTS.md` | Requisitos con ID `REQ-NN`, separados en **v1 / v2 / Fuera de alcance** | Al planificar | ~15 KB |
| `ROADMAP.md` | Fases `- [ ] Fase NN — título (REQ-..)`, marcadas `[x]` al cerrar | Al planificar | ~12 KB |
| `STATE.md` | `## Posición`, `## Decisiones`, `## Bloqueos` — lo que sobrevive entre sesiones | Al inicio de cada sesión | ~6 KB |
| `research/` | Stack, arquitectura, trampas conocidas del dominio | Al planificar | — |
| `phases/NN-slug/NN-CONTEXT.md` | Decisiones bloqueadas de la fase (salida de "discutir") | Al planificar esa fase | — |
| `phases/NN-slug/NN-MM-PLAN.md` | 1-3 tareas en XML con verificación incorporada | Al ejecutar ese plan | ~10 KB |
| `phases/NN-slug/NN-MM-SUMMARY.md` | Qué se hizo, qué cambió, evidencia pegada, hash del commit | Al verificar | — |
| `phases/NN-slug/NN-VERIFICATION.md` / `NN-UAT.md` | Verificación contra objetivos + aceptación del usuario | Al cerrar la fase | — |

Los topes son heurísticos (la idea de GSD es que lo que se carga siempre sea chico); si un archivo
los pasa, **resumir**, no seguir apilando. `gsd_check.py` los marca como MAYOR.

**Genérico = cero hardcode:** `.planning/` vive en el repo del usuario; este skill no guarda nada
de un proyecto puntual.

---

## 3. El ciclo por fase: discutir → planificar → ejecutar → verificar

### 3.0 Inicializar (una vez por milestone)
Preguntar hasta entender la idea completa (objetivos, restricciones, preferencias de stack, casos
de borde) → investigar el dominio si hace falta → escribir requisitos con ID en v1/v2/fuera de
alcance → armar el roadmap con fases que cubran **todos** los v1 → **el usuario aprueba**.

**Brownfield (2.0):** antes de inicializar, mapear el código existente — stack, arquitectura,
convenciones, zonas frágiles — y volcarlo en `research/codebase.md`. Las preguntas se enfocan en
lo que se agrega, no en lo que ya existe.

### 3.1 Discutir (`NN-CONTEXT.md`)
El roadmap tiene una o dos frases por fase: no alcanza para construirlo como el usuario lo
imagina. Detectar las **zonas grises** según qué se construye y preguntar solo esas:

- Visual → layout, densidad, interacciones, estados vacíos.
- API/CLI → formato de respuesta, flags, manejo de errores, verbosidad.
- Datos/ML → granularidad, ventana de validación, qué métrica manda, qué hacer con faltantes.
- Contenido → estructura, tono, profundidad.

Lo decidido queda **bloqueado** en `CONTEXT.md` y el planificador no lo vuelve a discutir. Si el
usuario quiere saltear esto, se usan defaults razonables y se dejan escritos como supuestos.

### 3.2 Planificar (`NN-MM-PLAN.md`)
1. Investigar cómo implementar la fase guiado por `CONTEXT.md`.
2. Partir en planes de **máximo 3 tareas**, cada uno ejecutable en un contexto fresco.
3. Preferir **rebanadas verticales** (una funcionalidad de punta a punta) a capas horizontales
   (todos los modelos, después todas las APIs): paralelizan mejor y cada una es verificable sola.
4. Formato obligatorio de cada plan:

```markdown
---
fase: 02
plan: 01
wave: 1
depends_on: []
requisitos: [REQ-03]
---
# Plan 02-01 — Endpoint de login

<task type="auto">
  <name>Crear endpoint de login</name>
  <files>src/api/auth/login.py, tests/test_login.py</files>
  <action>Validar credenciales contra la tabla users; devolver cookie httpOnly si son válidas,
  401 si no. Usar la librería de JWT ya confirmada en el entorno (ver PROJECT.md).</action>
  <verify>pytest tests/test_login.py -q termina con exit 0</verify>
  <done>Credenciales válidas devuelven cookie; inválidas devuelven 401</done>
</task>
```

- `<verify>` es **un comando ejecutable** (o la verificación mínima del módulo que corresponda en
  la tabla del `SKILL.md`), nunca "revisar que ande".
- `<done>` es el criterio observable de terminado.
- Texto con `&`, `<` o `>` dentro de una tarea se escribe como `&amp;`, `&lt;`, `&gt;` (si no, el
  XML no parsea y el gate lo marca).
5. **Chequear el plan contra los requisitos** antes de ejecutar: `gsd_check.py` + releer que cada
   REQ de la fase tenga al menos una tarea que lo cubra. Iterar hasta que pase (máx. 3 vueltas).

### 3.3 Ejecutar (waves + contexto fresco + commits atómicos)
- **Waves:** los planes se agrupan por dependencias (`gsd_check.py RUTA --waves` imprime el
  orden). Dentro de una wave se ejecutan en paralelo; las waves van en secuencia. Dos planes que
  tocan el mismo archivo no van en la misma wave.
- **Contexto fresco por plan:** en Claude Code, cada plan va a un sub-agente que carga solo
  `PROJECT.md` + `STATE.md` + su `CONTEXT.md` + su `PLAN.md`. El orquestador no programa: lanza,
  espera, integra y actualiza el estado. En claude.ai (sin sub-agentes): **un plan por turno**,
  arrancando del `STATE.md` y no de la conversación anterior.
- **Cada tarea pasa por Coder → QA → Executor** (`references/system-instructions.md`): el `<verify>`
  de la tarea es el gate y su salida real se pega en el `SUMMARY.md`.
- **Commit atómico por tarea**, apenas pasa su gate:
  `feat(02-01): crear endpoint de login` · `fix(02-01): …` · `docs(02-01): completar plan`.
  Así `git bisect` encuentra la tarea exacta que rompió algo y cada tarea se revierte sola.
- Al terminar el plan: escribir `NN-MM-SUMMARY.md` (qué cambió, evidencia, hash) y actualizar
  `STATE.md` (posición + decisiones nuevas + bloqueos).

### 3.4 Verificar (`NN-VERIFICATION.md` + `NN-UAT.md`)
1. **Automático:** cada requisito de la fase contra el código real (existe, tests verdes,
   comportamiento observable). Se registra en `VERIFICATION.md`.
2. **Aceptación del usuario (UAT):** extraer los entregables probables ("¿podés loguearte con
   email?") y recorrerlos de a uno, sí/no. Lo que falle se diagnostica (una hipótesis de causa
   raíz por intento) y se convierte en **planes de corrección** con el mismo formato XML, que
   vuelven a 3.3.
3. Solo con todo verde: marcar la fase `[x]` en `ROADMAP.md`. `gsd_check.py` bloquea una fase
   marcada `[x]` cuyos planes no tengan `SUMMARY.md`.

### 3.5 Cerrar milestone
Todas las fases `[x]` → auditar que el criterio de éxito de `PROJECT.md` se cumple → tag de
release → nuevo milestone con el mismo ciclo (los v2 pasan a ser candidatos a v1).

---

## 4. Context engineering — reglas de higiene

- **Lo que se carga siempre, chico:** `PROJECT.md` y `STATE.md` resumidos, nunca crecen sin
  control. Lo histórico va a `SUMMARY.md` (que no se carga salvo al verificar).
- **Pausa / retomar:** antes de cortar una sesión a mitad de fase, actualizar `STATE.md` con un
  handoff (dónde quedó, próximo paso exacto, archivos tocados). Al retomar, leer `STATE.md`
  primero — no reconstruir desde la conversación.
- **Alarma de context rot:** respuestas que empiezan a "resumir para ahorrar espacio", olvidar
  decisiones de `CONTEXT.md` o repetir errores ya corregidos → cortar, actualizar `STATE.md` y
  seguir en contexto fresco (sub-agente en Claude Code, chat nuevo en claude.ai con
  `PROJECT.md` + `STATE.md` + el plan en curso). Si el usuario tiene un skill que asesora cuándo
  abrir chat nuevo, ese skill manda en el cuándo; este módulo define el qué llevar.
- **Ideas que aparecen en el medio:** no se ejecutan en el momento; se anotan en
  `.planning/todos/` y se priorizan al planificar la fase siguiente.
- **Secretos:** `.planning/` se commitea, así que nunca lleva tokens, contraseñas ni datos
  personales. En Claude Code, poner `.env`, `*.pem`, `*.key` y carpetas de secretos en la deny
  list de lectura del proyecto.

---

## 5. Equivalencia por entorno

| Pieza | Claude Code | claude.ai |
|---|---|---|
| `.planning/` | Archivos reales en el repo, commiteados | Archivos generados en el sandbox y entregados; el usuario los sube a su repo |
| Contexto fresco | Sub-agente por plan | Un plan por turno / chat nuevo desde `STATE.md` |
| Waves paralelas | Sub-agentes en paralelo | Secuencial, respetando el orden de waves |
| Commits atómicos | `git commit` real por tarea | Mensajes de commit sugeridos por tarea en el `SUMMARY.md` — **PARCIAL** |
| UAT | El usuario prueba en su entorno | Idem, guiado de a un entregable |

---

## 6. Convivencia con el GSD oficial (deferencia)

Si en Claude Code ya está instalado el GSD oficial (`/gsd:help` o `/gsd-help` responde, o el repo
tiene `.planning/config.json` creado por él), **sus comandos mandan** y este módulo solo aporta:
el gate `gsd_check.py`, los gates por módulo de la tabla del `SKILL.md` para los `<verify>`, y el
ciclo Coder→QA→Executor dentro de cada tarea. Para instalarlo:
`npx get-shit-done-cc@latest --claude --local` (revisar antes en su repositorio cuál es el
paquete vigente; el proyecto cambió de organización en 2026). No es obligatorio: este módulo
funciona sin él, también en claude.ai.

---

## 7. Gate del módulo 19

- (a) `python scripts/gsd_check.py RUTA` en **VERDE** (exit 0): archivos núcleo presentes,
  todos los REQ v1 cubiertos por alguna fase, planes de ≤3 tareas con los 5 campos completos y
  sin placeholders, dependencias sin ciclos y waves coherentes, fases `[x]` con `SUMMARY.md`.
- (b) Cada `<verify>` de las tareas ejecutadas corrido con su salida real pegada en el
  `SUMMARY.md`.
- (c) Fase cerrada solo con `VERIFICATION.md` + UAT del usuario. Sin UAT = **PARCIAL**.

Autotest del gate: `python scripts/gsd_check.py --demo` → `AUTOTEST: OK`.
Tests: `pytest scripts/test_gsd_check.py -q`.
