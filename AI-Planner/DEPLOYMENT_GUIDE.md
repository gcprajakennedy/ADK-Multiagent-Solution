# 🚀 AI Trip Planner - Complete Deployment Guide

This guide will help you deploy your AI Trip Planner to Google Cloud Platform (GCP) with:
- **Backend**: Cloud Run (serverless container platform)
- **Frontend**: Firebase Hosting (static web hosting)
- **Database**: Firestore (already configured)

## 📋 Prerequisites

Before deploying, ensure you have:

1. **Google Cloud SDK (gcloud)** installed
   ```powershell
   # Check if installed
   gcloud --version
   ```
   If not installed, download from: https://cloud.google.com/sdk/docs/install

2. **Firebase CLI** installed
   ```powershell
   npm install -g firebase-tools
   ```

3. **Node.js and npm** installed
   ```powershell
   node --version
   npm --version
   ```

4. **Logged into Google Cloud and Firebase**
   ```powershell
   gcloud auth login
   firebase login
   ```

5. **GCP Project** created and billing enabled
   - Project ID: `integral-accord-472414-t0` (already configured)

## 🎯 Quick Deployment (Automated)

The easiest way to deploy both frontend and backend:

```powershell
# Run the automated deployment script
.\deploy-full.ps1
```

This script will:
1. ✅ Set up GCP project configuration
2. ✅ Enable required APIs (Cloud Run, Cloud Build, Container Registry)
3. ✅ Build and deploy backend to Cloud Run
4. ✅ Update frontend with backend URL
5. ✅ Build and deploy frontend to Firebase Hosting

**Total time**: 10-15 minutes

---

## 📖 Manual Deployment (Step-by-Step)

If you prefer to deploy manually or need to troubleshoot:

### Step 1: Configure GCP Project

```powershell
# Set your GCP project
gcloud config set project integral-accord-472414-t0

# Set default region
gcloud config set run/region us-central1
```

### Step 2: Enable Required APIs

```powershell
# Enable Cloud Run API
gcloud services enable run.googleapis.com

# Enable Container Registry API
gcloud services enable containerregistry.googleapis.com

# Enable Cloud Build API
gcloud services enable cloudbuild.googleapis.com

# Enable Vertex AI API (if not already enabled)
gcloud services enable aiplatform.googleapis.com
```

### Step 3: Deploy Backend to Cloud Run

```powershell
# Navigate to backend directory
cd backend

# Deploy using Cloud Build (automatically builds and deploys)
gcloud run deploy ai-trip-planner-backend `
  --source . `
  --platform managed `
  --region us-central1 `
  --allow-unauthenticated `
  --memory 2Gi `
  --cpu 2 `
  --timeout 300 `
  --max-instances 10 `
  --set-env-vars "GOOGLE_CLOUD_PROJECT=integral-accord-472414-t0" `
  --set-env-vars "VERTEX_AI_PROJECT=integral-accord-472414-t0" `
  --set-env-vars "VERTEX_AI_LOCATION=us-central1"

# Get the backend URL
gcloud run services describe ai-trip-planner-backend --region us-central1 --format 'value(status.url)'
```

**Expected Output:**
```
Service URL: https://ai-trip-planner-backend-XXXXX-uc.a.run.app
```

⚠️ **Important**: Save this URL! You'll need it for the frontend.

### Step 4: Configure Frontend for Production

```powershell
# Go back to project root
cd ..

# Update frontend/.env.production with your backend URL
# Replace YOUR_CLOUD_RUN_BACKEND_URL with the URL from Step 3
```

Edit `frontend/.env.production`:
```env
VITE_API_URL=https://ai-trip-planner-backend-XXXXX-uc.a.run.app
VITE_ENV=production
```

### Step 5: Build Frontend

```powershell
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Build for production
npm run build
```

This creates an optimized production build in `frontend/dist/`.

### Step 6: Deploy Frontend to Firebase Hosting

```powershell
# Go back to project root
cd ..

# Initialize Firebase (if not already done)
firebase init hosting
# Choose:
# - Use existing project: integral-accord-472414-t0
# - Public directory: frontend/dist
# - Configure as single-page app: Yes
# - Overwrite index.html: No

# Deploy to Firebase Hosting
firebase deploy --only hosting
```

**Expected Output:**
```
✔ Deploy complete!

Project Console: https://console.firebase.google.com/project/integral-accord-472414-t0/overview
Hosting URL: https://integral-accord-472414-t0.web.app
```

---

## ✅ Post-Deployment Verification

### 1. Test Backend

```powershell
# Check health endpoint
curl https://YOUR_BACKEND_URL/health

# Expected response:
# {
#   "status": "healthy",
#   "service": "AI Trip Planner - Vertex AI Edition",
#   "version": "2.0.0"
# }
```

### 2. Test Frontend

Visit your Firebase Hosting URL:
- `https://integral-accord-472414-t0.web.app`
- Try creating a test trip
- Verify the chat functionality works

### 3. Check Logs

**Backend Logs:**
```powershell
gcloud run services logs read ai-trip-planner-backend --region us-central1 --limit 50
```

**Firebase Hosting Logs:**
```powershell
firebase hosting:channel:list
```

---

## 🔧 Configuration & Environment Variables

### Backend Environment Variables (Cloud Run)

These are set during deployment:
- `GOOGLE_CLOUD_PROJECT`: Your GCP project ID
- `VERTEX_AI_PROJECT`: Same as above
- `VERTEX_AI_LOCATION`: Region for Vertex AI (us-central1)

To add more environment variables:
```powershell
gcloud run services update ai-trip-planner-backend `
  --region us-central1 `
  --set-env-vars "NEW_VAR=value"
```

### Frontend Environment Variables

Set in `frontend/.env.production`:
- `VITE_API_URL`: Your Cloud Run backend URL
- `VITE_ENV`: Set to "production"

---

## 🛠️ Troubleshooting

### Issue: Backend deployment fails

**Solution:**
1. Check if all required APIs are enabled
2. Verify your GCP project has billing enabled
3. Check logs: `gcloud run services logs read ai-trip-planner-backend --region us-central1`

### Issue: Frontend can't connect to backend

**Solution:**
1. Verify `frontend/.env.production` has correct backend URL
2. Check CORS settings in backend `main.py` (should allow all origins or your Firebase domain)
3. Rebuild frontend: `npm run build`
4. Redeploy: `firebase deploy --only hosting`

### Issue: "Permission denied" errors

**Solution:**
```powershell
# Grant necessary permissions
gcloud projects add-iam-policy-binding integral-accord-472414-t0 `
  --member="user:YOUR_EMAIL@gmail.com" `
  --role="roles/run.admin"

gcloud projects add-iam-policy-binding integral-accord-472414-t0 `
  --member="user:YOUR_EMAIL@gmail.com" `
  --role="roles/cloudbuild.builds.editor"
```

### Issue: Build timeout

**Solution:**
Increase timeout:
```powershell
gcloud run deploy ai-trip-planner-backend `
  --source . `
  --timeout 600  # 10 minutes
```

---

## 💰 Cost Estimation

### Cloud Run (Backend)
- **Free tier**: 2 million requests/month
- **After free tier**: ~$0.00002400 per request
- **Memory**: $0.0000025 per GB-second
- **CPU**: $0.00002400 per vCPU-second

**Estimated cost**: $5-20/month for moderate usage

### Firebase Hosting (Frontend)
- **Free tier**: 10 GB storage, 360 MB/day transfer
- **After free tier**: $0.026 per GB stored, $0.15 per GB transferred

**Estimated cost**: FREE for most small-medium projects

### Firestore (Database)
- **Free tier**: 1 GB storage, 50K reads, 20K writes per day
- **After free tier**: Read $0.06/100K, Write $0.18/100K

**Estimated cost**: FREE to $10/month

**Total estimated monthly cost**: $5-30 depending on traffic

---

## 🔄 Continuous Deployment

### Option 1: Manual Redeploy

```powershell
# Redeploy everything
.\deploy-full.ps1
```

### Option 2: GitHub Actions (Advanced)

Create `.github/workflows/deploy.yml`:
```yaml
name: Deploy to GCP

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Deploy Backend
        run: |
          gcloud run deploy ai-trip-planner-backend \
            --source ./backend \
            --region us-central1
      
      - name: Deploy Frontend
        run: |
          cd frontend
          npm install
          npm run build
          firebase deploy --only hosting
```

---

## 📊 Monitoring & Analytics

### Cloud Run Metrics

View in GCP Console:
- https://console.cloud.google.com/run/detail/us-central1/ai-trip-planner-backend

Monitor:
- Request count
- Request latency
- Memory utilization
- CPU utilization
- Error rate

### Firebase Hosting Analytics

View in Firebase Console:
- https://console.firebase.google.com/project/integral-accord-472414-t0/hosting

Monitor:
- Unique visitors
- Page views
- Bandwidth usage

---

## 🔐 Security Considerations

### 1. Enable Authentication for Backend (Optional)

```powershell
# Remove --allow-unauthenticated flag
gcloud run deploy ai-trip-planner-backend \
  --source . \
  --no-allow-unauthenticated
```

### 2. Restrict CORS Origins

Edit `backend/main.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://integral-accord-472414-t0.web.app"],  # Your Firebase domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 3. Set up Firebase Security Rules

Already configured in `firestore.rules` and `storage.rules`.

---

## 🎉 Success!

Your AI Trip Planner is now live on:
- **Frontend**: https://integral-accord-472414-t0.web.app
- **Backend**: https://ai-trip-planner-backend-XXXXX-uc.a.run.app

Share your app with the world! 🌍✈️

---

## 📞 Support

If you encounter issues:
1. Check the logs (see "Check Logs" section)
2. Review the troubleshooting section
3. Check GCP quotas: https://console.cloud.google.com/iam-admin/quotas

---

## 📝 Next Steps

1. ✅ Set up custom domain (optional)
2. ✅ Configure SSL certificate (automatic with Firebase Hosting)
3. ✅ Set up monitoring alerts
4. ✅ Enable Cloud CDN for better performance
5. ✅ Implement CI/CD pipeline

Happy deploying! 🚀
