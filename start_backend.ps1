# Manhua Generator Backend Startup Script
# PowerShell script to start the FastAPI backend server

Write-Host "Starting Manhua Generator Backend..." -ForegroundColor Green

# Activate virtual environment if it exists
if (Test-Path "venv\Scripts\Activate.ps1") {
    Write-Host "Activating virtual environment..." -ForegroundColor Yellow
    & .\venv\Scripts\Activate.ps1
}

# Check if config.yaml exists
if (-not (Test-Path "config.yaml")) {
    Write-Host "Error: config.yaml not found!" -ForegroundColor Red
    exit 1
}

# Start the server
Write-Host "Starting FastAPI server on port 11000..." -ForegroundColor Yellow
py -m uvicorn backend.app.main:app --host 0.0.0.0 --port 11000 --reload
