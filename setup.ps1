# Check prerequisites
Write-Host "Checking prerequisites..."
python --version
node --version
npm --version

# Create venv if not exists
if (-not (Test-Path "venv")) {
    Write-Host "Creating Python virtual environment..."
    python -m venv venv
}

# Activate venv
Write-Host "Activating virtual environment..."
.\venv\Scripts\Activate.ps1

# Install Backend Deps
Write-Host "Installing backend dependencies..."
pip install -r requirements.txt

# Install Frontend Deps
Write-Host "Installing frontend dependencies..."
cd frontend
npm install
cd ..

Write-Host "Setup complete!"
