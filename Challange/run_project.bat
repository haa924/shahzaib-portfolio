@echo off
title AgriSmart Launcher
echo ==============================================
echo        Starting AgriSmart AI Project
echo ==============================================
echo.
echo 1. Starting Backend Server (FastAPI on Port 8000)...
start "AgriSmart Backend" cmd /k "cd Backend && python -m uvicorn main:app --host 0.0.0.0 --port 8000"

echo 2. Waiting 5 seconds for backend initialization...
timeout /t 5 >nul

echo 3. Starting Frontend UI (Streamlit on Port 8501)...
start "AgriSmart Frontend" cmd /k "cd frontend && python -m streamlit run streamlit_app.py --server.port 8501"

echo.
echo ==============================================
echo Project Started!
echo Frontend URL: http://localhost:8501
echo Backend Docs: http://localhost:8000/docs
echo ==============================================
