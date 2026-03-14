@echo off
setlocal

set "PROJECT_ROOT=%~dp0"
set "VENV_PY=%PROJECT_ROOT%.venv\Scripts\python.exe"

powershell -NoProfile -ExecutionPolicy Bypass -File "%PROJECT_ROOT%run_local.ps1"

endlocal
