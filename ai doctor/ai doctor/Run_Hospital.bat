@echo off
title Al-Shifa AI Smart Hospital Launcher
color 0B
echo ===================================================================
echo     AL-SHIFA INTERNATIONAL AI SMART HOSPITAL
echo     Virtual OPD & Multi-Doctor Clinical Complex
echo ===================================================================
echo.
echo [1/2] Checking Python environment...
cd /d "%~dp0"

echo [2/2] Launching Hospital Web Application...
echo.
echo Application will automatically open in your default browser at:
echo http://localhost:8501
echo.
echo To STOP the hospital app, simply close this command window.
echo -------------------------------------------------------------------
echo.

python -m streamlit run app.py

pause
