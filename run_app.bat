@echo off
REM Portable runner for Windows: creates venv, installs the project, and runs the app
SETLOCAL ENABLEDELAYEDEXPANSION
cd /d "%~dp0"
if not exist "venv\Scripts\activate.bat" (
    echo Creating virtual environment...
    python -m venv venv
)
echo Activating virtual environment...
call "venv\Scripts\activate.bat"
echo Upgrading pip and installing dependencies...
python -m pip install --upgrade pip
if errorlevel 1 exit /b 1
python -m pip install -e .
if errorlevel 1 exit /b 1
if not exist ".env" (
    if exist ".env.example" (
        copy /y ".env.example" ".env" >nul
        echo Created .env from .env.example. Replace its placeholder secrets before production use.
    )
)
echo Starting the app...
python app.py
ENDLOCAL
