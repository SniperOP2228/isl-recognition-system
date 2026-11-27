@echo off
title ISL Recognition - Backend Server
echo ===================================================
echo Starting ISL Recognition FastAPI Backend Server...
echo ===================================================
cd /d "%~dp0"
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
pause
