@echo off
TITLE Vulnerability Scanner Installer

python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo Python is not installed. Please install from python.org.
    pause
    exit
)

REM Install dependencies quietly
pip install -r requirements.txt >nul

REM Clear screen
cls

echo Starting GUI...
python gui.py

pause