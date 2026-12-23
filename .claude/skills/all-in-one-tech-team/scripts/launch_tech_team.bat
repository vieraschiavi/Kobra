@echo off
REM Launcher — all-in-one-tech-team en Claude Code (Windows)
REM Equivale a: set CLAUDE_CODE_SUBAGENT_MODEL=haiku ^&^& claude --advisor opus [args]
REM --subagents NO existe como flag; el modelo de sub-agentes va por CLAUDE_CODE_SUBAGENT_MODEL.
REM Uso:  scripts\launch_tech_team.bat            (interactivo)
REM       scripts\launch_tech_team.bat -p "hola"  (args pasan a claude tal cual)
REM Overrides: set ADVISOR_MODEL=sonnet / set SUBAGENT_MODEL=sonnet antes de correrlo.
REM Beta del advisor: set CLAUDE_CODE_ENABLE_EXPERIMENTAL_ADVISOR_TOOL=true antes de correrlo.
setlocal
if "%ADVISOR_MODEL%"=="" set ADVISOR_MODEL=opus
if "%SUBAGENT_MODEL%"=="" set SUBAGENT_MODEL=haiku

where claude >nul 2>nul
if errorlevel 1 (
  echo ERROR: 'claude' no esta en el PATH. Instala Claude Code primero.
  exit /b 127
)

set CLAUDE_CODE_SUBAGENT_MODEL=%SUBAGENT_MODEL%
echo Lanzando: CLAUDE_CODE_SUBAGENT_MODEL=%SUBAGENT_MODEL% claude --advisor %ADVISOR_MODEL% %*
claude --advisor %ADVISOR_MODEL% %*
endlocal
