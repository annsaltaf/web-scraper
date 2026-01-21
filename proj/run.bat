@echo off
setlocal
REM Simple launcher for the web app (for demos)
REM Usage: double-click or run `run.bat`

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run.ps1" %*

endlocal
