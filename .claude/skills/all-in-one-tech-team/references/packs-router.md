# Packs (módulos 20 a 28): qué sub-skill para qué pedido

Atajo en castellano hacia `references/packs/INDICE.md`. Se elige UNA sub-skill (a veces dos en
secuencia), se busca su nombre en el índice (dice en qué tomo y en qué línea empieza), se lee SOLO
esa sección y se aplica con las reglas del `SKILL.md` principal. Los nombres van sin el pack: el
pack es el de la sección de esta tabla.

## 20 · Superpowers — disciplina de desarrollo

| Pedido | Sub-skill |
|---|---|
| «Quiero construir X», idea todavía verde, antes de diseñar | `brainstorming` |
| Hay spec o requisitos y falta el plan paso a paso | `writing-plans` |
| Ejecutar un plan escrito, yo mismo, tarea por tarea | `executing-plans` |
| Ejecutar un plan con sub-agentes, una tarea cada uno | `subagent-driven-development` |
| Dos o más tareas independientes en paralelo | `dispatching-parallel-agents` |
| Un bug, un test que falla o un comportamiento raro | `systematic-debugging` |
| Funcionalidad o arreglo nuevo, test primero | `test-driven-development` |
| Antes de decir «listo», «anda» o «pasa» | `verification-before-completion` |
| Pedir una revisión antes de mergear | `requesting-code-review` |
| Llegaron comentarios de una revisión | `receiving-code-review` |
| Aislar el trabajo en un worktree | `using-git-worktrees` |
| Terminó la implementación: mergear, PR o descartar | `finishing-a-development-branch` |
| Crear o probar una skill | `writing-skills` (si está `fabrica-skills` o `skill-creator`, mandan ellos) |
| «Por qué la sesión salió mal» | `diagnosing-superpowers` |
| Cómo se encadenan las skills del pack | `using-superpowers` (solo como guía del pack: su «invocá siempre una skill antes de responder» no rige afuera) |

## 21 · Matt Pocock — spec, tickets y entrevistas

| Pedido | Sub-skill |
|---|---|
| «Grilleame», «haceme de abogado del diablo con este plan» | `grill-me` o `grilling` |
| Entrevista que además deja ADR y glosario | `grill-with-docs` |
| Pasar la conversación a una spec | `to-spec` |
| Partir una spec o plan en tickets | `to-tickets` |
| Implementar desde spec o tickets | `implement-spec` / `implement` |
| Plan enorme, más de una sesión | `wayfinder` (si el proyecto ya usa GSD, el módulo 19 manda) |
| Módulos profundos, interfaces, costuras | `codebase-design`, `improve-codebase-architecture` |
| Lenguaje del dominio, glosario, ADR | `domain-modeling` |
| Bug difícil o regresión de rendimiento | `diagnosing-bugs` |
| Prototipo descartable para contestar una duda de diseño | `prototype` |
| Investigar en fuentes primarias | `research` |
| Revisar cambios desde un commit o rama | `code-review` |
| Escribir el cuerpo de un PR | `pr` |
| Retro de la sesión de código | `retro` |
| Triage de issues | `triage` |
| Asistente bash para pasos que solo hace una persona | `wizard` |
| Pasarle el trabajo a otro agente | `handoff` (o `claude-handoff`) |
| Decisión que tiene que contestar otra persona | `to-questionnaire` |
| «No entendí tu último mensaje» | `wait-what` |
| Enseñar un concepto en el propio proyecto | `teach` |
| Escribir para agentes (AGENTS.md, skills) | `writing-for-agents` |
| Hooks que bloquean git peligroso en Claude Code | `git-guardrails-claude-code` |
| Husky + lint-staged + tests en pre-commit | `setup-pre-commit` |
| Qué skill de este pack conviene | `ask-matt` |

Las del grupo «en desarrollo» (ver el índice) el autor no las cerró: se usan solo si se piden por nombre.

## 22 · Marketing — growth y product marketing

| Pedido | Sub-skill |
|---|---|
| Plan de marketing o go-to-market | `marketing-plan` |
| Ideas de crecimiento | `marketing-ideas` |
| Documento de contexto del producto (posicionamiento, ICP) | `product-marketing` (conviene arrancar por acá: las demás lo leen) |
| Página que no convierte | `cro` |
| Escribir o reescribir copy de una página | `copywriting`; corregir copy existente: `copy-editing` |
| Precio y empaquetado | `pricing`; la oferta en sí: `offers` |
| SEO: auditoría, arquitectura, schema, a escala | `seo-audit`, `site-architecture`, `schema`, `programmatic-seo`, `link-building` |
| Aparecer en respuestas de IA | `ai-seo` |
| Emails automáticos / cold email | `emails` / `cold-email`, `prospecting` |
| Anuncios y creatividades | `ads`, `ad-creative`, `image`, `video` |
| Analítica, tracking y atribución | `analytics`, `conversion-tracking`, `attribution`, `ab-testing` |
| Lanzamiento | `launch` |
| Onboarding, signup, paywalls, popups | `onboarding`, `signup`, `paywalls`, `popups` |
| Churn y referidos | `churn-prevention`, `referrals` |
| Competencia | `competitor-profiling`, `competitors`, `reverse-engineer-marketing` |
| Investigación de clientes | `customer-research` |
| Contenido y redes | `content-strategy`, `social` (para la marca propia del usuario mandan sus skills de contenido) |
| PR, eventos, comunidad, influencers, co-marketing | `public-relations`, `events`, `community-marketing`, `influencer-marketing`, `co-marketing` |
| Ventas | `sales-enablement`, `revops` |
| Varias opiniones expertas sobre una decisión | `marketing-council` |
| Tareas de marketing recurrentes para un agente | `marketing-loops` |
| Qué herramienta o API usar y cómo conectarla | `_herramientas` (los «Verified Partners» pagan al autor: son opciones, no recomendaciones) |

## 23 · UI UX Pro Max — diseño de producto

| Pedido | Sub-skill |
|---|---|
| Estilo, paleta, tipografías, checklist de UX para una pantalla o app | `ui-ux-pro-max` (correr su `scripts/search.py --design-system`, que está en `assets/packs/ui-ux-pro-max/`) |
| Tokens y especificación de componentes | `design-system` |
| Componentes con shadcn/ui y Tailwind | `ui-styling` |
| Identidad de marca y voz | `brand` |
| Logo, CIP, íconos, ruteo general de diseño | `design` |
| Banners para redes, anuncios o web | `banner-design` |
| Presentación en HTML con gráficos | `slides` (si el entorno tiene un tipo de artefacto de presentaciones, manda ese) |

## 24 · Graphify — mapa del código

`graphify`: arma el grafo (`graphify-out/`, con `GRAPH_REPORT.md`, JSON y HTML) y contesta
preguntas de arquitectura con él. Pide el paquete `graphifyy` (la sub-skill dice cómo instalarlo):
se avisa y se pide OK antes de instalar.

## 25 · REA — ingeniería inversa

`reverse-engineer-anything`: binarios nativos, apps Electron/JS, Android, firmware y web;
comparar versiones, decompilar, observar en ejecución. Pide el servidor o la CLI de REA. Solo
sobre software propio, con licencia que lo permita o con autorización expresa. Las `rea-*`
son para desarrollar el propio REA (bugs, formatos, CI, changelog).

## 26 · Dify — plataforma de apps LLM

`difyctl`: operar un servidor Dify (apps Workflow y Chatflow, plugins, publicar) con las
herramientas `dify_*` o con `difyctl`. Las demás del pack Dify son para contribuir al código de
Dify (backend, frontend, tests E2E, OpenSpec).

## 27 · HyperFrames — video desde HTML

| Pedido | Sub-skill |
|---|---|
| Hacer, editar o renderizar cualquier video (se lee primero) | `hyperframes` |
| Comandos: crear proyecto, revisar, vista previa, renderizar, diagnosticar | `hyperframes-cli` |
| Bloques listos: efectos, transiciones, subtítulos, gráficos, tarjetas | `hyperframes-registry` |
| Voz, música, efectos de sonido, imágenes, íconos, avatar, color del material | `media-use` |
| Rehacer o copiar un video existente | `reverse-any-video` |
| Un episodio nuevo con el estilo de una serie probada | `style-sampling` |
| Presentación navegable en HyperFrames | `slideshow` (si el entorno tiene un tipo de artefacto de presentaciones, manda ese) |
| Traer diseños o movimiento de Figma | `figma` |
| Pasar una composición de Remotion | `remotion-to-hyperframes` |

Pide Node, FFmpeg y Chrome (`doctor` lo revisa). Todo comando va por el lanzador
`hyperframes/scripts/plugin-cli.mjs`, con `HYPERFRAMES_NO_TELEMETRY=1` (ver el `SKILL.md` principal).

## 28 · AI Studio — webs con animación de scroll

`scrolltide-ai-studio`: elige una base, la hace correr, la adapta y la revisa a lo largo del scroll.
Sin el plugin se arma desde `patterns/` y `house-style.md`, que están en el tomo; las 12 webs completas
solo vienen con el plugin.
