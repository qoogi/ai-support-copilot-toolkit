@echo off
chcp 65001 >nul
cd /d "%~dp0"
python scripts\sync.py
echo.
echo Готово! Онови вкладку Cockpit (F5) у браузері.
pause
