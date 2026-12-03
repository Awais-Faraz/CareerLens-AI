@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title CareerLens AI
set "PORT=%~1"
if "%PORT%"=="" set "PORT=8501"

if not exist ".venv\Scripts\python.exe" (
    echo CareerLens AI has not been set up yet. Running setup first ...
    echo.
    call setup.bat
    if not exist ".venv\Scripts\python.exe" exit /b 1
)

".venv\Scripts\python.exe" -c "import streamlit" >nul 2>nul
if errorlevel 1 (
    echo The required packages are missing. Running setup again ...
    echo.
    call setup.bat
)

echo.
echo ============================================================
echo   Starting CareerLens AI on http://localhost:%PORT%
echo   Your browser will open automatically.
echo   Keep this window open while you use the app.
echo   Press Ctrl+C here to stop it.
echo ============================================================
echo.

REM Open the browser a few seconds after the server starts.
start "" /b powershell -NoProfile -Command "Start-Sleep -Seconds 5; Start-Process http://localhost:%PORT%"

".venv\Scripts\python.exe" -m streamlit run app.py --server.port %PORT% --server.headless true --browser.gatherUsageStats false
if errorlevel 1 (
    echo.
    echo [ERROR] The app stopped with an error.
    echo   - If the port is busy, run:  run.bat 8502
    echo   - See docs\TROUBLESHOOTING.md
    pause
)
