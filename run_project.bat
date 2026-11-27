@echo off
title ISL Recognition Project Launcher
echo ===================================================
echo Launching ISL Recognition Full Stack System...
echo ===================================================
cd /d "%~dp0"

echo [1/2] Starting FastAPI Backend on port 8000...
start "ISL Backend Server" cmd /k ".\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload"

timeout /t 3 /nobreak >nul

echo [2/2] Starting Vite Frontend on port 5173...
start "ISL Frontend Server" cmd /k "cd /d ""%~dp0\frontend"" && npm run dev"

echo.
echo ===================================================
echo System Launched Successfully!
echo Open your browser at: http://localhost:5173
echo Backend API Docs at:  http://127.0.0.1:8000/docs
echo ===================================================
pause
