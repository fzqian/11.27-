@echo off
title TIDE LAN SERVER - port 8000
cd /d "%~dp0"

set "PY=D:\workbuddy\resources\vendor\python\python.exe"
if not exist "%PY%" set "PY=python"

echo.
echo  ==========================================================
echo    TIDE Case Library  /  LAN Server
echo  ==========================================================
echo.
echo    Open on any phone or PC in the same WiFi:
echo.
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /c:"IPv4" ^| findstr "192.168"') do (
  for /f "tokens=* delims= " %%b in ("%%a") do echo        http://%%b:8000/lan.html
)
echo.
echo    Keep this window OPEN while sharing.
echo    Close it (or press Ctrl+C) to stop the server.
echo  ==========================================================
echo.

"%PY%" -m http.server 8000 --bind 0.0.0.0 --directory .
echo.
echo  Server stopped.
pause
