@echo off
title Warranty Tracker Server
echo =========================================
echo   Starting Warranty Tracker Django Server
echo =========================================

:: Change to project directory
cd /d C:\Users\ARB_Christian\Desktop\warranty_checker

:: Activate virtual environment
call venv\Scripts\activate

:: Ensure required packages are installed
echo Checking dependencies...
pip install --quiet --disable-pip-version-check python-dateutil >nul 2>&1

:: Get local IP automatically
setlocal enabledelayedexpansion
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /c:"IPv4 Address"') do (
    set ip=%%a
    set ip=!ip: =!
    goto got_ip
)
:got_ip

echo.
echo  Your local IP is %ip%
echo  You can access the app on:
echo  http://%ip%:8000
echo.

:: Run Django server on all interfaces
python manage.py runserver 0.0.0.0:8000

pause
