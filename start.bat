@echo off
REM RoboSTAR Backend Startup Script (Windows Batch)
echo Starting RoboSTAR Backend...
echo.

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Check migrations
echo Checking migrations...
python manage.py migrate --check

REM Start server
echo.
echo Starting Django development server...
echo Server will be available at http://127.0.0.1:8000/
echo Admin panel: http://127.0.0.1:8000/admin/
echo Press CTRL+C to stop the server
echo.

cd src
python manage.py runserver
cd ..
