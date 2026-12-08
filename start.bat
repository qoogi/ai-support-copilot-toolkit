@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Starting AI Support Copilot Studio...
python app.py
if errorlevel 1 (
    echo.
    echo Python 3.10+ is required. Download from https://python.org
    pause
)
