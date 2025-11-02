# 🔥 Firebase Multi-Site Deployment

Your AI Trip Planner is configured to deploy to your existing Firebase project **without affecting your other apps**.

## 📋 Configuration

- **Firebase Project**: `integral-accord-472414-t0`
- **Hosting Site**: `trip-planner-mvp`
- **Your App URL**: `https://trip-planner-mvp.web.app`

## ✅ How Multiple Sites Work

Your Firebase project now has multiple hosting sites:
```
integral-accord-472414-t0/
├── Your existing app(s) - unchanged ✓
└── trip-planner-mvp - AI Trip Planner (new)
```

Each site is **completely independent**:
- ✅ Separate URLs
- ✅ Separate deployments
- ✅ No interference with each other

## 🚀 Deploy Your AI Trip Planner

```powershell
.\deploy-full.ps1
```

This will **only** deploy to `trip-planner-mvp` site - your other apps won't be touched!

## 🌐 Your URLs After Deployment

- **AI Trip Planner Frontend**: `https://trip-planner-mvp.web.app`
- **AI Trip Planner Backend**: `https://ai-trip-planner-backend-xxxxx-uc.a.run.app`
- **Your other apps**: Unchanged and unaffected

## 🔄 Deploy Only Frontend (after changes)

If you only update the frontend:

```powershell
cd frontend
npm run build
cd ..
firebase deploy --only hosting:trip-planner
```

## 🔄 Deploy Only Backend (after changes)

If you only update the backend:

```powershell
cd backend
gcloud run deploy ai-trip-planner-backend --source . --region us-central1
cd ..
```

## 📊 View Your Sites in Firebase Console

Visit: https://console.firebase.google.com/project/integral-accord-472414-t0/hosting

You'll see all your hosting sites listed:
- Your existing app(s)
- trip-planner-mvp (AI Trip Planner)

Each can be managed independently.

## 🔐 Important Notes

1. **Shared Resources**: Firestore, Storage, and Authentication are shared across all sites in the project
2. **Billing**: Combined for all sites in the project
3. **Quotas**: Shared across the project (but generous in Firebase free tier)

## 🎯 Benefits of This Setup

- ✅ Single Firebase Console for all your apps
- ✅ Shared authentication (users can have accounts across apps)
- ✅ Shared Firestore database (if needed)
- ✅ Easier management
- ✅ No risk to existing apps

## 💡 Pro Tip

To see all your sites:
```powershell
firebase hosting:sites:list
```

To deploy all sites at once (if you have multiple):
```powershell
firebase deploy --only hosting
```

To deploy only your AI Trip Planner:
```powershell
firebase deploy --only hosting:trip-planner
```

---

## 🚀 Ready to Deploy?

Run this command from the project root:

```powershell
.\deploy-full.ps1
```

Your existing apps will remain completely untouched! 🎉
