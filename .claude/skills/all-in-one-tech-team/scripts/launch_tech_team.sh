#!/usr/bin/env bash
# Launcher — all-in-one-tech-team en Claude Code con advisor Opus + sub-agentes Haiku.
#
# Equivale a:   CLAUDE_CODE_SUBAGENT_MODEL=haiku claude --advisor opus [args...]
#
# Por qué no "claude --advisor opus --subagents haiku":
#   --advisor <modelo>  existe en Claude Code (verificado en 2.1.302).
#   --subagents         NO existe (error: unknown option '--subagents').
#                       El modelo de los sub-agentes se fija con CLAUDE_CODE_SUBAGENT_MODEL.
#
# Uso:
#   bash scripts/launch_tech_team.sh                 # sesión interactiva
#   bash scripts/launch_tech_team.sh -p "prompt"     # no interactivo (args pasan a claude tal cual)
#   bash scripts/launch_tech_team.sh --dry-run       # imprime el comando, no lo ejecuta
#   bash scripts/launch_tech_team.sh --beta          # agrega CLAUDE_CODE_ENABLE_EXPERIMENTAL_ADVISOR_TOOL=true
#   bash scripts/launch_tech_team.sh --demo          # autotest (no llama a claude)
#
# Overrides por entorno: ADVISOR_MODEL (default opus), SUBAGENT_MODEL (default haiku).
set -euo pipefail

ADVISOR_MODEL="${ADVISOR_MODEL:-opus}"
SUBAGENT_MODEL="${SUBAGENT_MODEL:-haiku}"
VALID_MODELS="haiku sonnet opus fable"

es_modelo_valido() {
  # Acepta alias conocidos o ID completo claude-*
  local m="$1"
  [ -z "$m" ] && return 1
  case " ${VALID_MODELS} " in *" ${m} "*) return 0 ;; esac
  [[ "$m" =~ ^claude-[a-z0-9.-]+$ ]] && return 0
  return 1
}

construir_comando() {
  # Imprime el comando final, un token por línea (para tests y dry-run).
  local beta="$1"; shift
  [ "$beta" = "1" ] && echo "CLAUDE_CODE_ENABLE_EXPERIMENTAL_ADVISOR_TOOL=true"
  echo "CLAUDE_CODE_SUBAGENT_MODEL=${SUBAGENT_MODEL}"
  echo "claude"
  echo "--advisor"
  echo "${ADVISOR_MODEL}"
  local a
  for a in "$@"; do echo "$a"; done
}

autotest() {
  local fallos=0
  _check() { # nombre, condición (0=ok)
    if [ "$2" -eq 0 ]; then echo "  OK    $1"; else echo "  FALLA $1"; fallos=$((fallos+1)); fi
  }
  echo "AUTOTEST launch_tech_team.sh"
  ADVISOR_MODEL=opus; SUBAGENT_MODEL=haiku
  local out r
  # 1. Normal: defaults
  out="$(construir_comando 0 | tr '\n' ' ')"
  [ "$out" = "CLAUDE_CODE_SUBAGENT_MODEL=haiku claude --advisor opus " ] && r=0 || r=1; _check "comando por defecto" $r
  # 2. Normal: args pasan intactos (incluye espacios)
  out="$(construir_comando 0 -p "hola mundo" | tail -2 | tr '\n' '|')"
  [ "$out" = "-p|hola mundo|" ] && r=0 || r=1; _check "passthrough de args con espacios" $r
  # 3. --beta agrega la variable experimental primero
  out="$(construir_comando 1 | head -1)"
  [ "$out" = "CLAUDE_CODE_ENABLE_EXPERIMENTAL_ADVISOR_TOOL=true" ] && r=0 || r=1; _check "flag --beta" $r
  # 4. Vacío / nulo: modelo vacío rechazado
  es_modelo_valido "" && r=1 || r=0; _check "modelo vacío rechazado" $r
  # 5. Extremo: inyección y modelo ajeno rechazados; ID completo y alias aceptados
  es_modelo_valido "opus; rm -rf /" && r=1 || r=0; _check "inyección rechazada" $r
  es_modelo_valido "gpt-4" && r=1 || r=0; _check "modelo ajeno rechazado" $r
  es_modelo_valido "claude-haiku-4-5-20251001" && r=0 || r=1; _check "ID completo aceptado" $r
  es_modelo_valido "opus" && r=0 || r=1; _check "alias opus aceptado" $r
  if [ "$fallos" -eq 0 ]; then echo "AUTOTEST: OK"; return 0; fi
  echo "AUTOTEST: FALLA ($fallos)"; return 1
}

main() {
  local dry=0 beta=0 args=()
  while [ $# -gt 0 ]; do
    case "$1" in
      --demo)    autotest; return $? ;;
      --dry-run) dry=1 ;;
      --beta)    beta=1 ;;
      *)         args+=("$1") ;;
    esac
    shift
  done

  if ! es_modelo_valido "$ADVISOR_MODEL"; then
    echo "ERROR: ADVISOR_MODEL inválido: '${ADVISOR_MODEL}' (usar: ${VALID_MODELS} o un ID claude-*)" >&2; return 2
  fi
  if ! es_modelo_valido "$SUBAGENT_MODEL"; then
    echo "ERROR: SUBAGENT_MODEL inválido: '${SUBAGENT_MODEL}' (usar: ${VALID_MODELS} o un ID claude-*)" >&2; return 2
  fi

  if [ "$dry" = "1" ]; then
    construir_comando "$beta" "${args[@]+"${args[@]}"}" | tr '\n' ' '; echo
    return 0
  fi

  if ! command -v claude >/dev/null 2>&1; then
    echo "ERROR: 'claude' no está en el PATH. Instalá Claude Code primero." >&2; return 127
  fi

  [ "$beta" = "1" ] && export CLAUDE_CODE_ENABLE_EXPERIMENTAL_ADVISOR_TOOL=true
  export CLAUDE_CODE_SUBAGENT_MODEL="$SUBAGENT_MODEL"
  exec claude --advisor "$ADVISOR_MODEL" "${args[@]+"${args[@]}"}"
}

main "$@"
