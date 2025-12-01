@echo off
echo ========================================
echo Ez Writer - AI Article Generator
echo ========================================
echo.
echo Starting Flask server...
echo.

cd /d "%~dp0"
.\pyembd-3139\python.exe ez_writer\app.py

pause
