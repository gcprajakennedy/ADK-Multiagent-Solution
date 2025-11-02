# ⚡ Quick Deploy - AI Trip Planner

## 🎯 One-Command Deployment

```powershell
.\deploy-full.ps1
```

That's it! The script will:
1. Deploy backend to Cloud Run
2. Build and deploy frontend to Firebase Hosting
3. Configure everything automatically

**Time**: ~10-15 minutes

---

## 📋 Pre-Deployment Checklist

Before running the script, make sure:

- [ ] Google Cloud SDK installed: `gcloud --version`
- [ ] Firebase CLI installed: `firebase --version`
- [ ] Logged into GCP: `gcloud auth login`
- [ ] Logged into Firebase: `firebase login`
- [ ] In the project root directory

---

## 🔍 What Happens During Deployment?

### Backend (Cloud Run)
- Builds Docker container from your code
- Deploys to `ai-trip-planner-backend` service
- Enables unauthenticated access
- Allocates 2GB memory, 2 CPUs
- Sets up environment variables for Vertex AI

### Frontend (Firebase Hosting)
- Installs npm dependencies
- Builds optimized production bundle
- Configures backend URL automatically
- Deploys to Firebase Hosting
- Enables CDN and SSL automatically

---

## ✅ After Deployment

Your app will be available at:
- **Frontend**: https://integral-accord-472414-t0.web.app
- **Backend**: https://ai-trip-planner-backend-xxxxx-uc.a.run.app

Test your backend:
```powershell
curl https://YOUR_BACKEND_URL/health
```

---

## 🐛 If Something Goes Wrong

1. **Check logs:**
   ```powershell
   # Backend logs
   gcloud run services logs read ai-trip-planner-backend --region us-central1 --limit 20
   
   # Firebase logs
   firebase hosting:channel:list
   ```

2. **Verify APIs are enabled:**
   ```powershell
   gcloud services list --enabled
   ```

3. **Check billing:**
   - Visit: https://console.cloud.google.com/billing

4. **Run deployment again:**
   ```powershell
   .\deploy-full.ps1
   ```

---

## 🔄 Redeploy After Changes

### Backend changes only:
```powershell
cd backend
gcloud run deploy ai-trip-planner-backend --source . --region us-central1
cd ..
```

### Frontend changes only:
```powershell
cd frontend
npm run build
cd ..
firebase deploy --only hosting
```

### Both:
```powershell
.\deploy-full.ps1
```

---

## 💡 Pro Tips

1. **Monitor costs**: https://console.cloud.google.com/billing
2. **View metrics**: https://console.cloud.google.com/run
3. **Custom domain**: Set up in Firebase Console
4. **Rollback**: `firebase hosting:rollback` for frontend

---

## 📞 Need Help?

See the full deployment guide: `DEPLOYMENT_GUIDE.md`
