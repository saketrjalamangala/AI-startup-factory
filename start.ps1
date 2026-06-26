# AI Startup Factory — Start Script (PowerShell)
# Starts both backend and frontend in separate windows

$ProjectRoot = $PSScriptRoot

# --- Backend ---
Write-Host "Starting backend..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$ProjectRoot\backend'; " +
    "if (-not (Test-Path 'venv')) { python -m venv venv }; " +
    ".\venv\Scripts\Activate.ps1; " +
    "pip install -r requirements.txt -q; " +
    "python -m uvicorn main:app --reload --port 8000"
) -WindowStyle Normal

Start-Sleep -Seconds 3

# --- Frontend ---
Write-Host "Starting frontend..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command",
    "cd '$ProjectRoot\frontend'; " +
    "npm install; " +
    "npm run dev"
) -WindowStyle Normal

Write-Host ""
Write-Host "AI Startup Factory is starting up!" -ForegroundColor Green
Write-Host "  Backend API:  http://localhost:8000" -ForegroundColor White
Write-Host "  Frontend:     http://localhost:5173" -ForegroundColor White
Write-Host "  API Docs:     http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "Copy .env.example to .env and fill in your API keys first." -ForegroundColor Yellow
