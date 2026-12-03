@echo off
title Stop Resume Project
echo =======================================================
echo           STOPPING RESUME PROJECT SERVERS
echo =======================================================
echo.

echo Stopping Backend on port 8000...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8000 ^| findstr LISTENING') do (
    taskkill /F /PID %%a 2>nul
)

echo Stopping Frontend on port 5173...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :5173 ^| findstr LISTENING') do (
    taskkill /F /PID %%a 2>nul
)

echo.
echo Servers stopped successfully!
timeout /t 2 >nul
