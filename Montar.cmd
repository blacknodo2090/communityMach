@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv .venv || exit /b 1
)
set "PY=.venv\Scripts\python.exe"
"%PY%" -m pip install -r requirements.txt || exit /b 1
if not exist ".instancia\app\servir_demo.py" (
  if exist ".instancia" exit /b 1
  setlocal EnableDelayedExpansion
  set "TMPINST=.instancia-preparando-!RANDOM!-!RANDOM!"
  "%PY%" preparar_demo.py "!TMPINST!" || exit /b 1
  ren "!TMPINST!" ".instancia" || exit /b 1
  endlocal
)
if not defined CM_PORT set "CM_PORT=18073"
echo Community Match: http://127.0.0.1:%CM_PORT%/#match
"%PY%" ".instancia\app\servir_demo.py" %CM_PORT%
