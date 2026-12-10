@echo off
chcp 65001 >nul
cd /d "%~dp0"
where opencode >nul 2>nul
if errorlevel 1 (
  echo OpenCode nao foi encontrado no PATH.
  echo Instale/configure o OpenCode e tente novamente.
  pause
  exit /b 1
)
opencode .
