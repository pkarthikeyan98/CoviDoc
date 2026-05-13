@echo off
setlocal enabledelayedexpansion
title CoviDoc - Starting...

echo.
echo  =============================================
echo    CoviDoc - Local Development Server
echo  =============================================
echo.

:: ── 1. Verify Python environment ──────────────────────────────────────────
if not exist "%~dp0server\env\python.exe" (
    echo  [SETUP] Python environment not found at server\env\
    echo.
    echo  Please set it up once:
    echo    cd server
    echo    conda create -p ./env python=3.11 -y
    echo    conda activate ./env
    echo    pip install -r requirements.txt
    echo.
    echo  Then run start.bat again.
    pause
    exit /b 1
)

:: ── 2. Verify Node modules ─────────────────────────────────────────────────
if not exist "%~dp0frontend\node_modules" (
    echo  [SETUP] node_modules not found - running npm install...
    echo.
    cd /d "%~dp0frontend"
    call npm install
    if errorlevel 1 (
        echo.
        echo  [ERROR] npm install failed. Make sure Node.js is installed:
        echo          https://nodejs.org/en/download/prebuilt-installer
        pause
        exit /b 1
    )
    cd /d "%~dp0"
    echo.
    echo  [SETUP] Frontend dependencies ready.
    echo.
)

:: ── 3. Start Flask backend ─────────────────────────────────────────────────
echo  [1/2] Starting Flask backend on http://localhost:5000 ...
start "CoviDoc Backend  (port 5000)" cmd /k "cd /d "%~dp0server" && env\python.exe application.py"

:: Give Flask time to initialise before opening the browser
timeout /t 3 /nobreak >nul

:: ── 4. Start Vite frontend ─────────────────────────────────────────────────
echo  [2/2] Starting React frontend on http://localhost:5173 ...
start "CoviDoc Frontend (port 5173)" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo.
echo  =============================================
echo    CoviDoc is starting up!
echo  =============================================
echo.
echo    Frontend  ->  http://localhost:5173
echo    Backend   ->  http://localhost:5000
echo.
echo    Default admin:  admin@admin.com  /  admin
echo.
echo    Close both terminal windows or run stop.bat to stop.
echo.
pause
endlocal
