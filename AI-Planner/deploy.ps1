# Complete Deployment Script for AI Trip Planner
# Deploys Backend to Cloud Run and Frontend to Firebase Hosting

Write-Host "========================================"
Write-Host "AI Trip Planner - Full Deployment"
Write-Host "========================================"
Write-Host ""

# Configuration
$PROJECT_ID = "integral-accord-472414-t0"
$REGION = "us-central1"
$SERVICE_NAME = "ai-trip-planner-backend"

Write-Host "Configuration:"
Write-Host "   Project ID: $PROJECT_ID"
Write-Host "   Region: $REGION"
Write-Host "   Service Name: $SERVICE_NAME"
Write-Host ""

# Step 1: Set the GCP project
Write-Host "Step 1: Setting GCP Project..."
gcloud config set project $PROJECT_ID

# Step 2: Enable required APIs
Write-Host ""
Write-Host "Step 2: Enabling required GCP APIs..."
Write-Host "   - Cloud Run API"
Write-Host "   - Container Registry API"
Write-Host "   - Cloud Build API"
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com
gcloud services enable cloudbuild.googleapis.com

# Step 3: Deploy Backend to Cloud Run
Write-Host ""
Write-Host "Step 3: Deploying Backend to Cloud Run..."
Write-Host "   This may take 5-10 minutes..."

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
    Write-Host "Backend deployment failed!"
    Set-Location ..
    exit 1
}

# Get the backend URL
$BACKEND_URL = (gcloud run services describe $SERVICE_NAME --region $REGION --format 'value(status.url)')
Write-Host ""
Write-Host "Backend deployed successfully!"
Write-Host "   Backend URL: $BACKEND_URL"

Set-Location ..

# Step 4: Update Frontend Environment
Write-Host ""
Write-Host "Step 4: Updating Frontend Configuration..."

# Create production env file with backend URL
$envPath = "frontend\.env.production"
"VITE_API_URL=$BACKEND_URL" | Out-File -FilePath $envPath -Encoding UTF8
"VITE_ENV=production" | Out-File -FilePath $envPath -Encoding UTF8 -Append
Write-Host "   Updated frontend/.env.production"

# Step 5: Build Frontend
Write-Host ""
Write-Host "Step 5: Building Frontend..."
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

# Step 6: Deploy Frontend to Firebase Hosting
Write-Host ""
Write-Host "Step 6: Deploying Frontend to Firebase Hosting..."
Write-Host "   Deploying to site: trip-planner-mvp"

firebase deploy --only hosting:trip-planner

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "Firebase deployment failed!"
    exit 1
}

# Step 7: Summary
Write-Host ""
Write-Host "========================================"
Write-Host "Deployment Complete!"
Write-Host "========================================"
Write-Host ""
Write-Host "Your Application URLs:"
Write-Host "   Backend (Cloud Run): $BACKEND_URL"
Write-Host "   Frontend (Firebase): https://trip-planner-mvp.web.app"
Write-Host ""
Write-Host "Next Steps:"
Write-Host "   1. Test your backend: $BACKEND_URL/health"
Write-Host "   2. Test your frontend at the Firebase URL above"
Write-Host "   3. Update any API keys in Firebase Console if needed"
Write-Host ""
Write-Host "To view logs:"
$logCmd = "gcloud run services logs read $SERVICE_NAME --region $REGION"
Write-Host "   Backend: $logCmd"
Write-Host "   Frontend: firebase hosting:channel:list"
Write-Host ""
