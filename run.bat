@echo off
title Krushi Mitra - Smart Agriculture Portal

cd /d C:\Krushi_Sahayak

call .venv-ai\Scripts\activate.bat

if errorlevel 1 (
    echo Python environment not found!
    pause
    exit /b 1
)

echo Starting Krushi Mitra...
python app.py

pause