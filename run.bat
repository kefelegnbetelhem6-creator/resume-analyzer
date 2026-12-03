@echo off
title Resume Project Launcher

echo           STARTING RESUME PROJECT
echo =======================================================
echo.
echo [1/2] Starting FastAPI Backend on http://127.0.0.1:8000 ...
start "Backend - FastAPI" cmd /k "cd /d "%~dp0backend" && (if exist venv\Scripts\activate.bat (call venv\Scripts\activate.bat) else (call ..\.venv\Scripts\activate.bat)) && uvicorn app.main:app --reload"

echo [2/2] Starting Vite Frontend on http://localhost:5173 ...
start "Frontend - Vite" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo.
echo Both Backend and Frontend are starting up!
echo Your browser (Chrome / Edge) will open automatically.

timeout /t 3 >nul
start http://localhost:5173
exit
