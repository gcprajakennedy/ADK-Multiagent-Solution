#!/bin/bash

# Deployment script for AI Trip Planner
echo "Starting deployment..."

# Set project ID
export PROJECT_ID="integral-accord-472414-t0"
export REGION="asia-south1"

# Set project
gcloud config set project $PROJECT_ID

# Enable required APIs
echo "Enabling required APIs..."
gcloud services enable aiplatform.googleapis.com
gcloud services enable maps-backend.googleapis.com
gcloud services enable places-backend.googleapis.com
gcloud services enable bigquery.googleapis.com
gcloud services enable firestore.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com

# Deploy Backend to Cloud Run
echo "Deploying backend to Cloud Run..."
cd backend
gcloud run deploy trip-planner-api \
  --source . \
  --region $REGION \
  --allow-unauthenticated \
  --set-env-vars GCP_PROJECT_ID=$PROJECT_ID \
  --platform managed

cd ..

# Build Frontend
echo "Building frontend..."
cd frontend
npm install
npm run build
cd ..

# Deploy Frontend to Firebase
echo "Deploying frontend to Firebase Hosting..."
firebase deploy --only hosting

echo "Deployment complete!"
echo "Backend API: https://trip-planner-api-[hash]-$REGION.a.run.app"
echo "Frontend: https://$PROJECT_ID.web.app"
