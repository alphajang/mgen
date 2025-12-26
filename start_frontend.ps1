# Manhua Generator Frontend Startup Script
# PowerShell script to start the Vue 3 frontend development server

Write-Host "Starting Manhua Generator Frontend..." -ForegroundColor Green

# Navigate to frontend directory
Set-Location frontend

# Check if node_modules exists
if (-not (Test-Path "node_modules")) {
    Write-Host "Installing dependencies..." -ForegroundColor Yellow
    npm install
}

# Start the development server
Write-Host "Starting Vite development server on port 11001..." -ForegroundColor Yellow
npm run dev
