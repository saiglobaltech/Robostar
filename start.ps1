# RoboSTAR Backend Startup Script
Write-Host "Starting RoboSTAR Backend..." -ForegroundColor Green

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Cyan
& .\.venv\Scripts\Activate.ps1

# Check if migrations are up to date
Write-Host "Checking migrations..." -ForegroundColor Cyan
python manage.py migrate --check

# Start Django development server
Write-Host "Starting Django development server..." -ForegroundColor Green
Write-Host "Server will be available at http://127.0.0.1:8000/" -ForegroundColor Yellow
Write-Host "Admin panel: http://127.0.0.1:8000/admin/" -ForegroundColor Yellow
Write-Host "Press CTRL+BREAK to stop the server" -ForegroundColor Red
Write-Host ""

cd src
python manage.py runserver
cd ..
