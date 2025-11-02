# Complete Deployment Script for AI Trip Planner
# Deploys Backend to Cloud Run and Frontend to Firebase Hosting

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "🚀 AI Trip Planner - Full Deployment" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Configuration
$PROJECT_ID = "integral-accord-472414-t0"
$REGION = "us-central1"
$SERVICE_NAME = "ai-trip-planner-backend"

Write-Host "📋 Configuration:" -ForegroundColor Yellow
Write-Host "   Project ID: $PROJECT_ID" -ForegroundColor White
Write-Host "   Region: $REGION" -ForegroundColor White
Write-Host "   Service Name: $SERVICE_NAME" -ForegroundColor White
Write-Host ""

# Step 1: Set the GCP project
Write-Host "Step 1: Setting GCP Project..." -ForegroundColor Green
gcloud config set project $PROJECT_ID

# Step 2: Enable required APIs
Write-Host ""
Write-Host "Step 2: Enabling required GCP APIs..." -ForegroundColor Green
Write-Host "   - Cloud Run API" -ForegroundColor White
Write-Host "   - Container Registry API" -ForegroundColor White
Write-Host "   - Cloud Build API" -ForegroundColor White
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com
gcloud services enable cloudbuild.googleapis.com

# Step 3: Deploy Backend to Cloud Run
Write-Host ""
Write-Host "Step 3: Deploying Backend to Cloud Run..." -ForegroundColor Green
Write-Host "   This may take 5-10 minutes..." -ForegroundColor Yellow

Set-Location backend

# Build and deploy using Cloud Build
gcloud run deploy $SERVICE_NAME `
  --source . `
  --platform managed `
  --region $REGION `
  --allow-unauthenticated `
  --memory 2Gi `
  --cpu 2 `
  --timeout 300 `
  --max-instances 10 `
  --set-env-vars "GOOGLE_CLOUD_PROJECT=$PROJECT_ID" `
  --set-env-vars "VERTEX_AI_PROJECT=$PROJECT_ID" `
  --set-env-vars "VERTEX_AI_LOCATION=us-central1"

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "❌ Backend deployment failed!" -ForegroundColor Red
    Set-Location ..
    exit 1
}

# Get the backend URL
$BACKEND_URL = (gcloud run services describe $SERVICE_NAME --region $REGION --format 'value(status.url)')
Write-Host ""
Write-Host "✅ Backend deployed successfully!" -ForegroundColor Green
Write-Host "   Backend URL: $BACKEND_URL" -ForegroundColor Cyan

Set-Location ..

# Step 4: Update Frontend Environment
Write-Host ""
Write-Host "Step 4: Updating Frontend Configuration..." -ForegroundColor Green

# Create production env file with backend URL
$envContent = @"
VITE_API_URL=$BACKEND_URL
VITE_ENV=production
"@

Set-Content -Path "frontend\.env.production" -Value $envContent
Write-Host '   ✓ Updated frontend/.env.production' -ForegroundColor White

# Step 5: Build Frontend
Write-Host ""
Write-Host "Step 5: Building Frontend..." -ForegroundColor Green
Set-Location frontend

npm install
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ npm install failed!" -ForegroundColor Red
    Set-Location ..
    exit 1
}

npm run build
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Frontend build failed!" -ForegroundColor Red
    Set-Location ..
    exit 1
}

Set-Location ..

# Step 6: Deploy Frontend to Firebase Hosting
Write-Host ""
Write-Host "Step 6: Deploying Frontend to Firebase Hosting..." -ForegroundColor Green
Write-Host '   Deploying to site: trip-planner-mvp' -ForegroundColor White

firebase deploy --only hosting:trip-planner

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "❌ Firebase deployment failed!" -ForegroundColor Red
    exit 1
}

# Step 7: Summary
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "✅ Deployment Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📍 Your Application URLs:" -ForegroundColor Yellow
Write-Host "   Backend (Cloud Run): $BACKEND_URL" -ForegroundColor Cyan
Write-Host '   Frontend (Firebase): https://trip-planner-mvp.web.app' -ForegroundColor Cyan
Write-Host ""
Write-Host "🔧 Next Steps:" -ForegroundColor Yellow
Write-Host "   1. Test your backend: $BACKEND_URL/health" -ForegroundColor White
Write-Host '   2. Test your frontend: Check Firebase Hosting URL' -ForegroundColor White
Write-Host "   3. Update any API keys in Firebase Console if needed" -ForegroundColor White
Write-Host ""
Write-Host "📖 To view logs:" -ForegroundColor Yellow
Write-Host ('   Backend: gcloud run services logs read ' + $SERVICE_NAME + ' --region ' + $REGION) -ForegroundColor White
Write-Host '   Frontend: firebase hosting:channel:list' -ForegroundColor White
Write-Host ""
