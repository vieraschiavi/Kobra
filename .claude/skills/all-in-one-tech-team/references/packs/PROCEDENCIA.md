# Procedencia de los packs

Agregados el 10-dic-2026 a pedido del usuario («usar todas estas skills y agregarlas bajo el ala
de la skill de ALL IN ONE»); HyperFrames y AI Studio, el 23-dic-2026. Son de terceros y su contenido no se cambió. claude.ai guarda una
skill de hasta 200 archivos y sin .zip adentro, y los packs traen más de mil, así que:

- El texto de cada sub-skill (su `SKILL.md` y cada `.md`) va en `references/packs/<pack>/tomo-N.md`,
  con un índice de líneas. Lo único que cambia son los destinos de los enlaces entre `.md`: ahora
  son anclas al lugar del tomo donde quedó ese texto.
- Los scripts y datos que las sub-skills corren van en `assets/packs/<pack>/`, con la misma ruta
  que en el repo.
- No vienen (se bajan del repo, en el commit fijado, a una carpeta de trabajo si hacen falta):
  metadatos de Codex/OpenAI de cada skill (`*/agents/*.yaml`);
  casos de evaluación del autor (`*/evals/*`);
  tests del autor (`*/tests/*`);
  fuentes tipográficas (`*.ttf`);
  licencias de las fuentes (`*/canvas-fonts/*`);
  CLIs de terceros del pack Marketing (`tools/clis/*`);
  recetas y snippets de GTM del pack Marketing (`skills/conversion-tracking/assets/*`);
  tests del autor (`*.test.mjs`);
  muestras HTML y fuentes de los estilos de HyperFrames (vienen con su plugin) (`skills/hyperframes/assets/*`);
  motor de audio, efectos y LUT de HyperFrames (viene con su plugin) (`skills/media-use/*`);
  proyectos de prueba del autor (`skills/remotion-to-hyperframes/assets/*`);
  las 12 webs completas de AI Studio: su licencia deja usarlas pero no redistribuirlas (vienen con su plugin) (`skills/scrolltide-ai-studio/library/[!I]*.md`);
  y los enlaces a documentos del repo que no son de una sub-skill (`docs/`, `CONTRIBUTING.md`).

Para bajar un repo en su commit fijado (con permiso del usuario y en una carpeta de trabajo):

```bash
git init <carpeta> && cd <carpeta> && git remote add origin https://github.com/<repo>
git fetch --depth 1 origin <commit> && git checkout FETCH_HEAD
```

| Pack | Sub-skills | Repo · commit fijado | Zip de origen | En la skill |
|---|---|---|---|---|
| Superpowers (Jesse Vincent) | 15 | `obra/superpowers` · `22f0b463e7a5e579904dd6211a520321035526f7` | superpowers-main.zip: igual al commit | 1 tomo(s), 15 scripts/datos |
| Skills de Matt Pocock | 40 | `mattpocock/skills` · `de544d8daf3a6da0c6e55fee8b0c136bef0b1b8e` | skills-main.zip: igual al commit | 1 tomo(s), 4 scripts/datos |
| Marketing Skills (Corey Haines) | 53 | `coreyhaines31/marketingskills` · `e3c5fbbd53ff1d45fd9e868025a78f23064383e3` | marketingskills-main.zip: igual al commit | 7 tomo(s), 5 scripts/datos |
| UI UX Pro Max (Next Level Builder) | 7 | `nextlevelbuilder/ui-ux-pro-max-skill` · `95b29e8302d486bb41278b3e0d3602637d7e059a` | ui-ux-pro-max-skill-main.zip: igual al commit | 1 tomo(s), 88 scripts/datos |
| Graphify (Graphify Labs) | 1 | `Graphify-Labs/graphify` · `10e7522ede1b4ddd1421bdc6c710988dfe9bc35a` | graphify-8.zip: más de 10 MB, el conector no lo baja; rama v8 de GitHub | 1 tomo(s), 0 scripts/datos |
| REA · Reverse Engineer Anything (morluto) | 7 | `morluto/rea` · `8cee5a4039af2d731f62e3ad4708624fd35d35b7` | rea-main.zip: más de 10 MB, el conector no lo baja; main de GitHub | 1 tomo(s), 0 scripts/datos |
| Dify (LangGenius) | 7 | `langgenius/dify` · `a281f3aef71b5b93e048b142183a73f128054d63` | dify-main.zip: más de 10 MB, el conector no lo baja; main de GitHub | 1 tomo(s), 0 scripts/datos |
| HyperFrames (HeyGen) | 9 | `heygen-com/hyperframes` · `c0a47f10f427f87c9b08ce7f035fbf15b81329e5` | — (directo de GitHub, plugin 0.10.64) | 2 tomo(s), 13 scripts/datos |
| AI Studio (Scrolltide) | 1 | `scrolltide/ai-studio-skill` · `c8c10b236cb6be5ad3bb30e31b51bfe521ad23a8` | — (directo de GitHub, plugin 1.1.0) | 1 tomo(s), 1 scripts/datos |

Licencias completas: `LICENCIAS.md`.

## Qué quedó afuera y por qué

- Matt Pocock: `skills/deprecated/` (el autor las dio de baja) y `.out-of-scope/`.
- UI UX Pro Max: `cli/assets/skills/` (copia de las mismas skills para el instalador), la galería, las capturas y los proyectos de ejemplo.
- Dify: `e2e/fixtures/.../SKILL.md` (material de prueba de sus tests, no es una skill) y el resto del repo (la plataforma).
- REA: la copia de `.cursor-plugin/skills/reverse-engineer-anything` (es la misma skill) y el resto del repo (el motor).
- Marketing: su carpeta `tools/` entra como apoyo (sección `_herramientas`) porque las sub-skills la
  enlazan. El registro marca «Verified Partners» que pagan al autor: son opciones, no recomendaciones.
- HyperFrames: `skills/community/` (el autor las baja a pedido) y el resto del repo (el motor, que corre por npm).
- AI Studio: las 12 webs de `library/` (queda su `INDEX.md`); están completas en el plugin instalado.
- Graphify, REA y Dify traen su paquete, servidor o CLI aparte (`graphifyy` en PyPI, `rea-agents` en npm, `difyctl`): la sub-skill dice cómo; no se instala nada solo.

## Cómo actualizar

Bajar los repos, dejarlos como dice la ayuda de `scripts/armar_packs.py`, cambiar los commits de
`PACKS` y correr `python3 -I scripts/armar_packs.py <carpeta de la skill> <carpeta de origen>`:
rearma tomos, scripts y datos, índice, licencias y esta procedencia, y frena si la skill pasa de
200 archivos o si queda un .zip adentro.
