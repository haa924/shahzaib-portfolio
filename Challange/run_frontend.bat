@echo off
title AgriSmart Frontend
cd frontend
python -m streamlit run streamlit_app.py --server.port 8501
pause
