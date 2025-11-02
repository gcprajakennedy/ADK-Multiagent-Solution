# Cleanup script - Remove all unnecessary files

Write-Host "Starting cleanup..." -ForegroundColor Cyan

# Remove backend service files (keep only essentials)
$servicesToRemove = @(
    "backend/app/services/vertex_gemini_service.py",
    "backend/app/services/enhanced_travel_concierge.py",
    "backend/app/services/vertex_agent_service.py",
    "backend/app/services/cultural_service.py",
    "backend/app/services/weather_service.py",
    "backend/app/services/safety_service.py",
    "backend/app/services/mcp_client_service.py"
)

foreach ($file in $servicesToRemove) {
    if (Test-Path $file) {
        Remove-Item $file -Force
        Write-Host "Deleted: $file" -ForegroundColor Yellow
    }
}

# Remove API endpoints (keep only reasoning and payment)
$apiToRemove = @(
    "backend/app/api/v1/trips.py",
    "backend/app/api/v1/bookings.py",
    "backend/app/api/v1/recommendations.py",
    "backend/app/api/v1/users.py",
    "backend/app/api/v1/agents.py",
    "backend/app/api/v1/vertex_chat.py"
)

foreach ($file in $apiToRemove) {
    if (Test-Path $file) {
        Remove-Item $file -Force
        Write-Host "Deleted: $file" -ForegroundColor Yellow
    }
}

# Remove documentation files
$docsToRemove = @(
    "*.md"
)

Get-ChildItem -Filter "*.md" | Where-Object { $_.Name -ne "README.md" } | ForEach-Object {
    Remove-Item $_.FullName -Force
    Write-Host "Deleted: $($_.Name)" -ForegroundColor Yellow
}

# Remove test files
if (Test-Path "backend/test_reasoning_engine.py") {
    Remove-Item "backend/test_reasoning_engine.py" -Force
    Write-Host "Deleted: test_reasoning_engine.py" -ForegroundColor Yellow
}

# Remove BigQuery service (not needed for simple flow)
if (Test-Path "backend/app/services/bigquery_service.py") {
    Remove-Item "backend/app/services/bigquery_service.py" -Force
    Write-Host "Deleted: bigquery_service.py" -ForegroundColor Yellow
}

Write-Host "`nCleanup complete!" -ForegroundColor Green
Write-Host "`nKept:" -ForegroundColor Cyan
Write-Host "  - Frontend (complete)" -ForegroundColor Green
Write-Host "  - backend/app/services/vertex_reasoning_engine_service.py" -ForegroundColor Green
Write-Host "  - backend/app/services/mock_payment.py" -ForegroundColor Green
Write-Host "  - backend/app/services/payment.py" -ForegroundColor Green
Write-Host "  - backend/app/services/firebase_service.py" -ForegroundColor Green
Write-Host "  - backend/app/services/maps_service.py" -ForegroundColor Green
Write-Host "  - backend/app/api/v1/reasoning.py" -ForegroundColor Green
Write-Host "  - backend/app/api/v1/payments.py" -ForegroundColor Green
