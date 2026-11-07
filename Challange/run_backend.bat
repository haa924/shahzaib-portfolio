@echo off
title AgriSmart Backend
cd Backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000
pause
