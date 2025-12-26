# Start Backend and Frontend in separate windows
Start-Process powershell -ArgumentList "-NoExit", "-Command", ".\start_backend.ps1"
Start-Process powershell -ArgumentList "-NoExit", "-Command", ".\start_frontend.ps1"
