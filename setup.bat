@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title CareerLens AI - Setup
echo.
echo ============================================================
echo   CareerLens AI - one-time setup
echo ============================================================
echo.

REM ---- 1. Find a working Python (3.10 or newer) -------------------------
set "PY="
py -3 -c "import sys" >nul 2>nul && set "PY=py -3"
if not defined PY (
    python -c "import sys" >nul 2>nul && set "PY=python"
)
if not defined PY (
    echo [ERROR] Python was not found on this computer.
    echo.
    echo   1. Download Python 3.12 from https://www.python.org/downloads/
    echo   2. Run the installer and TICK the box "Add python.exe to PATH".
    echo   3. Close this window and double-click setup.bat again.
    echo.
    echo   Note: if typing "python" opens the Microsoft Store, install Python
    echo   from python.org instead.
    goto :fail
)

%PY% -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Your Python is too old. CareerLens AI needs Python 3.10 or newer
    echo         ^(3.11 or 3.12 recommended^). Your version:
    %PY% --version
    echo   Install a newer version from https://www.python.org/downloads/
    goto :fail
)
echo [OK] Found Python:
%PY% --version
echo.

REM ---- 2. Create the virtual environment ------------------------------
if exist ".venv\Scripts\python.exe" (
    echo [OK] Virtual environment already exists.
) else (
    echo Creating virtual environment in .venv ...
    %PY% -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Could not create the virtual environment.
        echo         Make sure this folder is not read-only and that you extracted the ZIP first.
        goto :fail
    )
)

REM ---- 3. Install dependencies ------------------------------------------
echo.
echo Installing packages ^(this can take 2-5 minutes the first time^) ...
".venv\Scripts\python.exe" -m pip install --upgrade pip >nul 2>nul
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo [ERROR] Package installation failed.
    echo   - Check your internet connection and run setup.bat again.
    echo   - If you use a very new Python version ^(3.14+^), install Python 3.12 instead.
    echo   - See docs\TROUBLESHOOTING.md for more help.
    goto :fail
)

REM ---- 4. Check that everything imports ---------------------------------
echo.
echo Checking the installation ...
".venv\Scripts\python.exe" -c "import streamlit, pandas, numpy, sklearn, plotly, fitz, reportlab; print('All packages import correctly.')" 2>nul
if errorlevel 1 (
    ".venv\Scripts\python.exe" -c "import streamlit, pandas, numpy, sklearn, plotly, pymupdf, reportlab; print('All packages import correctly.')"
    if errorlevel 1 (
        echo [ERROR] A package could not be imported. Run setup.bat again or see docs\TROUBLESHOOTING.md.
        goto :fail
    )
)

echo.
echo ============================================================
echo   Setup finished successfully.
echo   Next step: double-click run.bat to start CareerLens AI.
echo ============================================================
echo.
pause
exit /b 0

:fail
echo.
echo Setup did not finish. Fix the problem above and run setup.bat again.
echo.
pause
exit /b 1
