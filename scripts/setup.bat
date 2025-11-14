@echo off
REM Teams Interview Bot - Setup Script for Windows

echo ======================================
echo Teams Interview Bot - Setup
echo ======================================
echo.

REM Check Python version
echo Checking Python version...
python --version
if %errorlevel% neq 0 (
    echo Error: Python not found. Please install Python 3.8 or higher
    exit /b 1
)

REM Create virtual environment
echo.
echo Creating virtual environment...
if not exist "venv" (
    python -m venv venv
    echo Virtual environment created
) else (
    echo Virtual environment already exists
)

REM Activate virtual environment
echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo.
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo.
echo Installing dependencies...
pip install -r requirements.txt

REM Install Playwright browsers
echo.
echo Installing Playwright browsers...
playwright install chromium

REM Create necessary directories
echo.
echo Creating directories...
if not exist "data\recordings" mkdir data\recordings
if not exist "data\transcripts" mkdir data\transcripts
if not exist "data\reports" mkdir data\reports
if not exist "data\backups" mkdir data\backups
if not exist "logs" mkdir logs

REM Copy environment file if it doesn't exist
echo.
if not exist ".env" (
    echo Creating .env file from template...
    copy .env.example .env
    echo Please edit .env file with your credentials
) else (
    echo .env file already exists
)

echo.
echo ======================================
echo Setup completed successfully!
echo ======================================
echo.
echo Next steps:
echo 1. Edit .env file with your Teams credentials and API keys
echo 2. Edit config/questions.json with your interview questions
echo 3. Activate virtual environment: venv\Scripts\activate.bat
echo 4. Run the bot: python main.py
echo.
echo For more information, see README.md
echo.

pause
