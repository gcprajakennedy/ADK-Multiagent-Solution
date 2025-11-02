# 🚀 FINAL START INSTRUCTIONS - ONE TIME SETUP

## ✅ **What I Fixed**

1. ✅ Replaced `main.py` with working Vertex AI version
2. ✅ Frontend configured to use `/api/v1/reasoning/query`
3. ✅ Created automated startup script
4. ✅ Backed up old main.py to `main_backup.py`

---

## 🎯 **START THE APP - ONE COMMAND**

### **Option 1: Automatic (Recommended)**

```powershell
.\START_BOTH_SERVERS.ps1
```

This will:
- ✅ Clean all Python cache
- ✅ Start backend in new window
- ✅ Start frontend in new window  
- ✅ Test backend health
- ✅ Open browser automatically

**Two new windows will open. Keep them both running!**

---

### **Option 2: Manual (If Option 1 doesn't work)**

**Terminal 1 - Backend:**
```powershell
cd backend
python -m uvicorn main:app --reload --port 8000
```

**Wait for:**
```
✅ ADK Reasoning Engine initialized successfully
✅ Reasoning router loaded at /api/v1/reasoning
INFO: Application startup complete.
```

**Terminal 2 - Frontend:**
```powershell
cd frontend
npm run dev
```

**Wait for:**
```
➜  Local:   http://localhost:5173/
```

**Then open browser:** `http://localhost:5173/`

---

## ✅ **Verification Steps**

### **1. Check Backend Health**

Open new terminal:
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/health"
```

**Expected:**
```json
{
  "status": "healthy",
  "vertex_ai_reasoning_engine": "connected"
}
```

### **2. Check Reasoning Endpoint**

```powershell
Invoke-WebRequest -Uri "http://localhost:8000/api/v1/reasoning/status"
```

**Expected:**
```json
{
  "status": "operational",
  "reasoning_engine_id": "4021982748079030272",
  "enabled": true
}
```

### **3. Test Complete Flow**

```powershell
$body = @{prompt = "Test"} | ConvertTo-Json
Invoke-WebRequest -Uri "http://localhost:8000/api/v1/reasoning/query" -Method POST -ContentType "application/json" -Body $body
```

**Expected:** 200 OK with AI response

---

## 🎨 **What You Should See**

### **In Backend Terminal:**
```
INFO: Starting AI Trip Planner - Vertex AI Edition
🚀 Initializing Vertex AI Reasoning Engine (ADK)...
📍 Project: integral-accord-472414-t0
📍 Location: us-central1
📍 Reasoning Engine ID: 4021982748079030272
✅ Vertex AI Reasoning Engine initialized successfully!
✅ ADK agents are ready to use
✅ Reasoning router loaded at /api/v1/reasoning
INFO: Application startup complete.
INFO: Uvicorn running on http://0.0.0.0:8000
```

### **In Frontend Terminal:**
```
VITE v5.4.21  ready in 800 ms
➜  Local:   http://localhost:5173/
➜  Network: use --host to expose
```

### **In Browser:**
```
┌──────────────────────────────────────────┐
│  🤖 AI Travel Assistant      🟢 Live     │
│  ⚡ Powered by Vertex AI                 │
├──────────────────────────────────────────┤
│                                          │
│  🤖 Welcome! I'm your AI assistant...   │
│                                          │
│  Quick prompts:                          │
│  [🏔️ Himachal] [🏖️ Goa] [🕌 Rajasthan]   │
│                                          │
├──────────────────────────────────────────┤
│  Type message...            [Send 📨]    │
└──────────────────────────────────────────┘
```

---

## 🧪 **Test the Chat**

1. **Open:** `http://localhost:5173/`
2. **Type:** "Plan a 3-day trip to Goa"
3. **Press:** Enter
4. **See:** AI response with complete itinerary
5. **Ask follow-up:** "Add water sports to day 2"
6. **See:** AI remembers previous plan!

---

## ❌ **If Still Getting 404**

### **Check 1: Is Backend Running?**
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/health"
```

If this fails, backend isn't running. Start it again.

### **Check 2: Is Correct main.py Loaded?**
```powershell
cd backend
Get-Content main.py | Select-String "main_vertex"
```

Should show: `"main:app"` now points to Vertex AI version

### **Check 3: Are Routes Available?**
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/api/docs"
```

Open in browser. Should show:
- ✅ `/api/v1/reasoning/query` endpoint
- ✅ `/api/v1/reasoning/status` endpoint

### **Check 4: Clear Browser Cache**
Hard refresh: **Ctrl + Shift + R**

---

## 🔧 **Still Not Working?**

Run the diagnostic:
```powershell
cd backend
python test_import_reasoning.py
```

**Should show:**
```
✅ reasoning module imported successfully
   Router: <fastapi.routing.APIRouter>
   Routes: ['/query']
```

If this fails, there's an import error. Share the error message.

---

## 📋 **What Changed**

| File | Status | Purpose |
|------|--------|---------|
| `backend/main.py` | ✅ REPLACED | Now loads Vertex AI reasoning engine |
| `backend/main_backup.py` | 📦 BACKUP | Your old main.py (saved) |
| `backend/main_vertex.py` | 📄 TEMPLATE | Original working version |
| `frontend/src/pages/HomePage.tsx` | ✅ UPDATED | Chat UI calls `/api/v1/reasoning/query` |
| `START_BOTH_SERVERS.ps1` | ✅ NEW | Automated startup script |

---

## 🎯 **Architecture**

```
User types in chat
    ↓
Frontend: POST /api/v1/reasoning/query
    ↓
Backend: reasoning.py endpoint
    ↓
vertex_adk_service.py
    ↓
Vertex AI Reasoning Engine (GCP)
    ID: 4021982748079030272
    ↓
ADK Agents:
  • Weather Agent
  • Cultural Agent
  • Dining Agent
  • Transport Agent
  • Activities Agent
  • Coordinator Agent
    ↓
Real-time response back to user
```

---

## ✅ **Success Criteria**

- ✅ Backend starts without errors
- ✅ See "✅ ADK Reasoning Engine initialized successfully"
- ✅ Frontend loads at localhost:5173
- ✅ Can send messages in chat
- ✅ Receives AI responses (not 404)
- ✅ Follow-up questions work

---

## 🎉 **Next Steps After Success**

Once it works:

1. **Try these queries:**
   - "What's the weather in Manali?"
   - "Plan a 5-day trip to Kerala"
   - "Suggest romantic destinations"

2. **Test context:**
   - Ask: "Plan a trip to Goa"
   - Then: "Make it more adventurous"
   - AI remembers the Goa context!

3. **Explore:**
   - Click quick prompt buttons
   - Try different destinations
   - Ask follow-up questions

---

## 📞 **Get Help**

If you're still stuck, check:

1. **Backend logs** - Look for error messages
2. **Browser console** (F12) - Check Network tab
3. **Run:** `python check_backend_routes.py`

Share the output if you need help.

---

**Everything is now configured. Just run the startup script and it should work!** 🚀
