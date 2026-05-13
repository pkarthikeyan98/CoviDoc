@echo off
setlocal enabledelayedexpansion
title CoviDoc - Stopping...

echo.
echo  =============================================
echo    CoviDoc - Stopping Servers
echo  =============================================
echo.

:: ── Kill Flask backend on port 5000 ───────────────────────────────────────
echo  Stopping Flask backend (port 5000)...
set FOUND_5000=0
for /f "tokens=5" %%P in ('netstat -aon 2^>nul ^| findstr ":5000 " ^| findstr "LISTENING"') do (
    taskkill /F /PID %%P >nul 2>&1
    if not errorlevel 1 (
        echo    Killed PID %%P
        set FOUND_5000=1
    )
)
if !FOUND_5000!==0 echo    Nothing running on port 5000.

echo.

:: ── Kill Vite dev server on port 5173 ─────────────────────────────────────
echo  Stopping React frontend (port 5173)...
set FOUND_5173=0
for /f "tokens=5" %%P in ('netstat -aon 2^>nul ^| findstr ":5173 " ^| findstr "LISTENING"') do (
    taskkill /F /PID %%P >nul 2>&1
    if not errorlevel 1 (
        echo    Killed PID %%P
        set FOUND_5173=1
    )
)
if !FOUND_5173!==0 echo    Nothing running on port 5173.

echo.
echo  =============================================
echo    CoviDoc stopped.
echo  =============================================
echo.
pause
endlocal
