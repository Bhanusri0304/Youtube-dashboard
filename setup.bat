@echo off
REM Setup script for YouTube Analytics Dashboard on Windows

echo ==========================================
echo YouTube Analytics Dashboard - Setup
echo ==========================================
echo.

REM Check Python version
echo Checking Python version...
python --version

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
) else (
    echo Virtual environment already exists
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo Installing dependencies from requirements.txt...
pip install -r requirements.txt

echo.
echo ==========================================
echo Setup Complete!
echo ==========================================
echo.
echo Next steps:
echo 1. Configure .env file with your credentials:
echo    - YOUTUBE_API_KEY=your_key_here
echo    - DB_USER=your_user
echo    - DB_PASSWORD=your_password
echo    - DB_HOST=localhost
echo    - DB_NAME=youtube_analytics
echo.
echo 2. Initialize the database:
echo    python db_setup.py
echo.
echo 3. Run the application:
echo    streamlit run app.py
echo.
echo The app will open at http://localhost:8501
echo.
pause
