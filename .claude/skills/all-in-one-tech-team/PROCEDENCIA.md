# Procedencia de este skill

Copia del skill personal `all-in-one-tech-team` (29 módulos, versión del 23-dic-2026), activado a
nivel proyecto para que cargue en cualquier sesión de Claude Code que abra este repo. Se mantiene en
su origen, no acá: para actualizarlo se reemplaza la carpeta entera por la versión nueva.

Los packs de terceros (módulos 20 a 28) llevan su repo, commit y licencia en
`references/packs/PROCEDENCIA.md` y `references/packs/LICENCIAS.md`.

## Cambios respecto del original (repetirlos al actualizar la copia)

1. `scripts/cicd_check.py`: el token de GitHub de ejemplo de la demo se arma en tiempo de ejecución.
   Escrito entero, el escaneo de secretos de GitHub lo toma por uno real y puede bloquear el push.
2. `references/casos-test.md` y `references/casos-disparo.txt`: los prompts de prueba van sin nombres
   de empresas ni de sistemas internos.
3. `references/packs/PROCEDENCIA.md` y `scripts/armar_packs.py`: sin los identificadores de los
   archivos privados de donde salieron los packs.
