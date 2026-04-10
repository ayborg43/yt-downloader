@echo off
title YouTube High Quality Downloader
cd /d "%~dp0"

:: Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in your PATH.
    echo Please install Python from https://python.org
    pause
    exit /b
)

:: Run the script
python yt_downloader.py

:: If the script crashes or finishes, pause so the user can see the output
if %errorlevel% neq 0 (
    echo.
    echo [!] The program exited with an error. 
    echo [TIP] Try running: pip install -r requirements.txt
    pause
) else (
    echo.
    echo Process finished.
    pause
)
