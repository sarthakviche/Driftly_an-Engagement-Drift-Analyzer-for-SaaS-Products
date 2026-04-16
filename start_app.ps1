# Engagement Drift Analyzer - Startup Script
# This script starts both the backend and frontend concurrently.

Write-Host "==> Starting Engagement Drift Analyzer..." -ForegroundColor Cyan

# 0. Clean up frontend config (Next.js 14 doesn't support .ts configs)
if (Test-Path "frontend\next.config.ts") {
    Write-Host "   - Cleaning up next.config.ts (using .mjs instead)..."
    Remove-Item "frontend\next.config.ts" -Force
}

# 1. Start Backend (Ensure deps are installed)
Start-Process powershell -ArgumentList "-NoExit -Command cd backend; .\venv\Scripts\activate; pip install -r requirements.txt; uvicorn app.main:app --reload --port 8000" -WindowStyle Normal

# 2. Wait a few seconds for backend to initialize
Start-Sleep -Seconds 3

# 3. Start Frontend
Start-Process powershell -ArgumentList "-NoExit -Command cd frontend; npm install; npm run dev" -WindowStyle Normal

Write-Host "✅ Both servers are starting in new windows." -ForegroundColor Green
Write-Host "   - Backend: http://localhost:8000"
Write-Host "   - Frontend: http://localhost:3000"
