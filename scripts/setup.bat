@echo off
REM Setup script for Organization Management Service (Windows)

echo Setting up Organization Management Service...

REM Create virtual environment
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Create .env file from template if it doesn't exist
if not exist ".env" (
    echo Creating .env file from template...
    copy .env.example .env
    echo Please update .env with your MongoDB URI and JWT secret
)

echo Setup complete! Run 'venv\Scripts\activate.bat' to activate the virtual environment
echo Then run 'uvicorn app.main:app --reload --port 8000' to start the server
pause
