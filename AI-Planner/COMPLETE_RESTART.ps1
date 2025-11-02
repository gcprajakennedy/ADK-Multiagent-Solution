# Complete restart with full cleanup
Write-Host "================================================================================" -ForegroundColor Red
Write-Host "  COMPLETE CLEANUP AND RESTART" -ForegroundColor Red
Write-Host "================================================================================" -ForegroundColor Red
Write-Host ""

# Step 1: Kill all Python processes
Write-Host "Step 1: Killing all Python processes..." -ForegroundColor Yellow
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Write-Host "  All Python processes terminated" -ForegroundColor Green

# Step 2: Delete ALL .pyc files
Write-Host ""
Write-Host "Step 2: Removing ALL Python cache files..." -ForegroundColor Yellow
Get-ChildItem -Path "backend" -Include "*.pyc" -Recurse -Force | Remove-Item -Force -ErrorAction SilentlyContinue
Get-ChildItem -Path "backend" -Include "__pycache__" -Recurse -Force | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
Write-Host "  All cache files deleted" -ForegroundColor Green

# Step 3: Verify main.py is correct
Write-Host ""
Write-Host "Step 3: Verifying main.py..." -ForegroundColor Yellow
$firstLine = Get-Content "backend\main.py" -First 1
if ($firstLine -like "*Vertex AI*") {
    Write-Host "  main.py is correct (Vertex AI version)" -ForegroundColor Green
} else {
    Write-Host "  WARNING: main.py might not be the Vertex AI version!" -ForegroundColor Red
    Write-Host "  First line: $firstLine" -ForegroundColor Gray
}

# Step 4: Start backend
Write-Host ""
Write-Host "Step 4: Starting CLEAN backend..." -ForegroundColor Yellow
Write-Host "  Opening in NEW window..." -ForegroundColor Gray

$backendScript = @"
Set-Location backend
Write-Host '================================================================================' -ForegroundColor Cyan
Write-Host '  BACKEND - CLEAN START' -ForegroundColor Cyan  
Write-Host '================================================================================' -ForegroundColor Cyan
Write-Host ''
Write-Host 'Watch for these lines:' -ForegroundColor Yellow
Write-Host '  ✅ Vertex AI Reasoning Engine initialized successfully' -ForegroundColor Gray
Write-Host '  ✅ Reasoning router loaded at /api/v1/reasoning' -ForegroundColor Gray
Write-Host ''
python -m uvicorn main:app --reload --port 8000
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendScript

Write-Host "  Backend window opened" -ForegroundColor Green
Write-Host "  Waiting 8 seconds for full initialization..." -ForegroundColor Gray
Start-Sleep -Seconds 8

# Step 5: Test backend
Write-Host ""
Write-Host "Step 5: Testing backend endpoints..." -ForegroundColor Yellow

try {
    $health = Invoke-WebRequest -Uri "http://localhost:8000/health" -TimeoutSec 5
    $healthData = $health.Content | ConvertFrom-Json
    Write-Host "  Health: $($healthData.status)" -ForegroundColor Green
    
    # Test reasoning endpoint
    try {
        $testBody = @{prompt = "test"} | ConvertTo-Json
        $reasoningTest = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/reasoning/query" -Method POST -Body $testBody -ContentType "application/json" -TimeoutSec 10
        Write-Host "  Reasoning endpoint: WORKING ✅" -ForegroundColor Green
    } catch {
        if ($_.Exception.Response.StatusCode -eq 404) {
            Write-Host "  Reasoning endpoint: NOT FOUND ❌" -ForegroundColor Red
            Write-Host ""
            Write-Host "  PROBLEM: The reasoning endpoint is still not loaded!" -ForegroundColor Red
            Write-Host "  Check the backend window for import errors" -ForegroundColor Yellow
        } else {
            Write-Host "  Reasoning endpoint: Available (got $($_.Exception.Response.StatusCode))" -ForegroundColor Yellow
        }
    }
} catch {
    Write-Host "  Backend not responding yet. Wait a few more seconds..." -ForegroundColor Yellow
}

# Step 6: List available endpoints
Write-Host ""
Write-Host "Step 6: Checking available endpoints..." -ForegroundColor Yellow
try {
    $openapi = Invoke-WebRequest -Uri "http://localhost:8000/openapi.json" -TimeoutSec 5
    $openapiData = $openapi.Content | ConvertFrom-Json
    $paths = $openapiData.paths.PSObject.Properties.Name

    Write-Host "  Available endpoints:" -ForegroundColor Cyan
    foreach ($path in $paths | Sort-Object) {
        if ($path -like "*reasoning*") {
            Write-Host "    $path" -ForegroundColor Green
        } else {
            Write-Host "    $path" -ForegroundColor Gray
        }
    }
    
    if ($paths -contains "/api/v1/reasoning/query") {
        Write-Host ""
        Write-Host "  ✅ SUCCESS! Reasoning endpoint is available!" -ForegroundColor Green
    } else {
        Write-Host ""
        Write-Host "  ❌ PROBLEM: Reasoning endpoint NOT in list!" -ForegroundColor Red
    }
} catch {
    Write-Host "  Could not get endpoint list" -ForegroundColor Red
}

# Step 7: Start frontend
Write-Host ""
Write-Host "Step 7: Starting frontend..." -ForegroundColor Yellow

$frontendScript = @"
Set-Location frontend
Write-Host '================================================================================' -ForegroundColor Cyan
Write-Host '  FRONTEND' -ForegroundColor Cyan
Write-Host '================================================================================' -ForegroundColor Cyan
npm run dev
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendScript
Write-Host "  Frontend window opened" -ForegroundColor Green

# Final instructions
Write-Host ""
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "  SETUP COMPLETE" -ForegroundColor Green
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "  If you saw '✅ SUCCESS! Reasoning endpoint is available!':" -ForegroundColor White
Write-Host "    → Press any key to open browser" -ForegroundColor Green
Write-Host ""
Write-Host "  If you saw '❌ PROBLEM: Reasoning endpoint NOT in list!':" -ForegroundColor White
Write-Host "    → Check backend window for errors" -ForegroundColor Red
Write-Host "    → Share the backend output if you need help" -ForegroundColor Red
Write-Host ""
Write-Host "================================================================================" -ForegroundColor Cyan

$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

Start-Process "http://localhost:5173"

Write-Host ""
Write-Host "Browser opened! You can close this window." -ForegroundColor Green
