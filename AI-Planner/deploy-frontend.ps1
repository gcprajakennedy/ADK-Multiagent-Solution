# Deploy Frontend Only to Firebase Hosting

Write-Host "========================================"
Write-Host "AI Trip Planner - Frontend Deployment"
Write-Host "========================================"
Write-Host ""

# Backend URL (already deployed)
$BACKEND_URL = "https://ai-trip-planner-backend-wi4ymd3osa-uc.a.run.app"

Write-Host "Step 1: Updating Frontend Configuration..."
$envPath = "frontend\.env.production"
"VITE_API_URL=$BACKEND_URL" | Out-File -FilePath $envPath -Encoding UTF8
"VITE_ENV=production" | Out-File -FilePath $envPath -Encoding UTF8 -Append
Write-Host "   Updated frontend/.env.production"
Write-Host "   Backend URL: $BACKEND_URL"
Write-Host ""

Write-Host "Step 2: Building Frontend..."
Set-Location frontend

npm install
if ($LASTEXITCODE -ne 0) {
    Write-Host "npm install failed!"
    Set-Location ..
    exit 1
}

npm run build
if ($LASTEXITCODE -ne 0) {
    Write-Host "Frontend build failed!"
    Set-Location ..
    exit 1
}

Set-Location ..

Write-Host ""
Write-Host "Step 3: Deploying to Firebase Hosting..."
Write-Host "   Deploying to site: trip-planner-mvp"

firebase deploy --only hosting:trip-planner

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "Firebase deployment failed!"
    exit 1
}

Write-Host ""
Write-Host "========================================"
Write-Host "Deployment Complete!"
Write-Host "========================================"
Write-Host ""
Write-Host "Your Application URLs:"
Write-Host "   Backend: $BACKEND_URL"
Write-Host "   Frontend: https://trip-planner-mvp-57d24.web.app"
Write-Host ""
Write-Host "Test your app:"
Write-Host "   Backend health: $BACKEND_URL/health"
Write-Host "   Frontend: https://trip-planner-mvp-57d24.web.app"
Write-Host ""
