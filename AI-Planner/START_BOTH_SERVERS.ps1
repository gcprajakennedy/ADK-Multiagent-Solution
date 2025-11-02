# PowerShell script to start both backend and frontend
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "  AI Trip Planner - Conversational Edition Startup" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

# Check if running in correct directory
if (-not (Test-Path "backend") -or -not (Test-Path "frontend")) {
    Write-Host "ERROR: Must run from AI-Planner root directory!" -ForegroundColor Red
    Write-Host "Current directory: $(Get-Location)" -ForegroundColor Yellow
    pause
    exit 1
}

Write-Host "Step 1: Cleaning Python cache..." -ForegroundColor Yellow
Remove-Item -Path "backend\__pycache__" -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item -Path "backend\app\__pycache__" -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item -Path "backend\app\api\__pycache__" -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item -Path "backend\app\api\v1\__pycache__" -Recurse -Force -ErrorAction SilentlyContinue
Write-Host "  Cache cleaned!" -ForegroundColor Green

Write-Host ""
Write-Host "Step 2: Starting Backend (FastAPI + Vertex AI)..." -ForegroundColor Yellow
Write-Host "  This will open in a NEW window" -ForegroundColor Gray

$backendScript = @"
Set-Location backend
Write-Host '================================================================================' -ForegroundColor Cyan
Write-Host '  BACKEND - Vertex AI Reasoning Engine' -ForegroundColor Cyan
Write-Host '================================================================================' -ForegroundColor Cyan
python -m uvicorn main:app --reload --port 8000
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendScript

Write-Host "  Backend starting in new window..." -ForegroundColor Green
Write-Host "  Waiting 5 seconds for backend to initialize..." -ForegroundColor Gray
Start-Sleep -Seconds 5

Write-Host ""
Write-Host "Step 3: Testing Backend..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -TimeoutSec 10 -ErrorAction Stop
    $data = $response.Content | ConvertFrom-Json
    Write-Host "  Backend Status: $($data.status)" -ForegroundColor Green
    Write-Host "  Vertex AI: $($data.vertex_ai_reasoning_engine)" -ForegroundColor Green
} catch {
    Write-Host "  WARNING: Backend not responding yet. Give it a few more seconds..." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Step 4: Starting Frontend (React + Vite)..." -ForegroundColor Yellow
Write-Host "  This will open in a NEW window" -ForegroundColor Gray

$frontendScript = @"
Set-Location frontend
Write-Host '================================================================================' -ForegroundColor Cyan
Write-Host '  FRONTEND - React Chat Interface' -ForegroundColor Cyan
Write-Host '================================================================================' -ForegroundColor Cyan
npm run dev
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendScript

Write-Host "  Frontend starting in new window..." -ForegroundColor Green

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "  STARTUP COMPLETE!" -ForegroundColor Green
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Backend:  http://localhost:8000" -ForegroundColor Yellow
Write-Host "  Frontend: http://localhost:5173" -ForegroundColor Yellow
Write-Host ""
Write-Host "  TWO NEW WINDOWS should have opened:" -ForegroundColor Cyan
Write-Host "    1. Backend window (shows Vertex AI initialization)" -ForegroundColor Gray
Write-Host "    2. Frontend window (shows Vite dev server)" -ForegroundColor Gray
Write-Host ""
Write-Host "  Next step:" -ForegroundColor Yellow
Write-Host "    Open browser to http://localhost:5173" -ForegroundColor White
Write-Host ""
Write-Host "  To stop servers:" -ForegroundColor Yellow
Write-Host "    Press Ctrl+C in BOTH new windows" -ForegroundColor White
Write-Host ""
Write-Host "================================================================================" -ForegroundColor Cyan

# Wait for user
Write-Host ""
Write-Host "Press any key to open browser..." -ForegroundColor Green
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

# Open browser
Start-Process "http://localhost:5173"

Write-Host ""
Write-Host "Browser opened! You can now close this window." -ForegroundColor Green
Write-Host "Keep the two server windows running!" -ForegroundColor Yellow
Write-Host ""
