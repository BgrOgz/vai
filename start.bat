@echo off
echo === ISG Voice Agent Baslatiliyor ===
echo.

REM Backend'i başlat
echo [1/2] Backend API baslatiliyor (port 8000)...
start "ISG Backend" cmd /k "cd /d %~dp0\backend && ..\venv\Scripts\uvicorn.exe main:app --host 0.0.0.0 --port 8000 --reload"

REM 2 saniye bekle
timeout /t 2 /nobreak >nul

REM Frontend'i tarayıcıda aç
echo [2/2] Frontend aciliyor...
start "" "%~dp0\frontend\index.html"

echo.
echo === Sistem HAZIR ===
echo Backend:  http://localhost:8000
echo API Docs: http://localhost:8000/docs
echo Frontend: browser'da acildi
echo.
pause
