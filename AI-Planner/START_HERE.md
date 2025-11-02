# 🚀 START HERE - Conversational AI Homepage

## ✅ **What This Does**

Your homepage is now a **conversational AI chat** that connects to your **Vertex AI Reasoning Engine** deployed on GCP (`4021982748079030272`) with ADK agents inside.

---

## 🎯 **Quick Start - 3 Steps**

### **Step 1: Start Backend** (Terminal 1)

**Option A: Using the batch file**
```powershell
.\START_CONVERSATIONAL_APP.bat
```

**Option B: Manual command**
```powershell
cd backend
python -m uvicorn main_vertex:app --reload --port 8000
```

**✅ Wait for this output:**
```
✅ Vertex AI Reasoning Engine initialized successfully!
✅ ADK agents are ready to use
✅ Reasoning router loaded at /api/v1/reasoning
```

**⚠️ IMPORTANT: Keep this terminal running!**

---

### **Step 2: Start Frontend** (Terminal 2 - NEW)

```powershell
cd frontend
npm run dev
```

**✅ Wait for:**
```
➜  Local:   http://localhost:5173/
```

**⚠️ IMPORTANT: Keep this terminal running too!**

---

### **Step 3: Open Browser**

Navigate to: **`http://localhost:5173/`**

You'll see a chat interface. Try:
- Type: "Plan a 5-day trip to Goa"
- Click quick prompt buttons
- Ask follow-up questions!

---

## 🧪 **Verify It's Working**

### **Test 1: Check Backend**
Open a 3rd terminal:
```powershell
Invoke-WebRequest -Uri "http://localhost:8000/health"
```

**Expected:**
```json
{
  "status": "healthy",
  "vertex_ai_reasoning_engine": "connected",
  "reasoning_engine_id": "4021982748079030272"
}
```

### **Test 2: Check Reasoning Status**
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

### **Test 3: Send Test Message**
```powershell
$body = @{prompt = "Hello"} | ConvertTo-Json
Invoke-WebRequest -Uri "http://localhost:8000/api/v1/reasoning/query" -Method POST -ContentType "application/json" -Body $body
```

**Expected:** 200 OK with AI response

---

## 🎨 **What You'll See**

```
┌─────────────────────────────────────────────────┐
│  🤖 AI Travel Assistant            🟢 Live      │
│  ⚡ Powered by Vertex AI Reasoning Engine       │
├─────────────────────────────────────────────────┤
│                                                 │
│  🤖 Welcome message...                          │
│                                                 │
│  Quick prompts: [🏔️ Himachal] [🏖️ Goa] ...      │
│                                                 │
├─────────────────────────────────────────────────┤
│  Type your message...              [Send 📨]    │
└─────────────────────────────────────────────────┘
```

---

## 🔧 **Architecture**

```
Frontend (React)
    ↓ POST /api/v1/reasoning/query
Backend (main_vertex.py)
    ↓ vertex_adk_service.query()
Vertex AI Reasoning Engine (GCP)
    ↓ Uses ADK Agents:
    • Weather Agent
    • Cultural Agent  
    • Dining Agent
    • Transport Agent
    • Activities Agent
    • Coordinator Agent
    ↓
Complete AI Response
```

---

## ❌ **Troubleshooting**

### **Problem: Backend won't start**

**Error:** `ModuleNotFoundError: No module named 'app'`

**Fix:**
```powershell
cd backend
# Make sure you're IN the backend directory
python -m uvicorn main_vertex:app --reload --port 8000
```

---

### **Problem: "404 Not Found"**

**Cause:** Backend not running or wrong endpoint

**Fix:**
1. Check backend is running (look for "Application startup complete")
2. Test: `Invoke-WebRequest -Uri "http://localhost:8000/health"`
3. Check: `http://localhost:8000/api/docs` to see available endpoints

---

### **Problem: "Service unavailable" (503)**

**Cause:** Vertex AI Reasoning Engine not initialized

**Fix:**
```powershell
# Check GCP authentication
gcloud auth application-default login
gcloud config set project integral-accord-472414-t0

# Restart backend
```

Check backend logs for:
```
✅ Vertex AI Reasoning Engine initialized successfully!
```

If you see:
```
❌ Failed to initialize Reasoning Engine
```

Then there's a GCP auth or connection issue.

---

### **Problem: Chat sends but no response**

**Check:**
1. Backend terminal - look for errors
2. Browser console (F12) - check Network tab
3. Test endpoint directly (see Test 3 above)

**Common cause:** Session management issue

**Fix:** Clear browser cache and reload

---

### **Problem: "Reasoning router NOT found"**

**Cause:** You're running old `main.py` instead of `main_vertex.py`

**Fix:**
```powershell
# Make sure you use main_vertex, not main
python -m uvicorn main_vertex:app --reload --port 8000
```

---

## 📊 **Success Checklist**

- ✅ Backend starts without errors
- ✅ Sees "✅ ADK Reasoning Engine initialized"
- ✅ `/health` returns `"vertex_ai_reasoning_engine": "connected"`
- ✅ Frontend loads chat interface
- ✅ Can send messages
- ✅ Receives AI responses
- ✅ Follow-up questions maintain context

---

## 🎉 **Success!**

If everything works, you now have:

✅ **Conversational AI homepage**
✅ **Direct connection to Vertex AI Reasoning Engine**
✅ **ADK agents providing real-time data**
✅ **Session-based conversation memory**
✅ **Production-ready architecture**

---

## 📝 **Key Files**

- **Backend:** `backend/main_vertex.py` (clean Vertex AI version)
- **Frontend:** `frontend/src/pages/HomePage.tsx` (chat UI)
- **Service:** `backend/app/services/vertex_adk_service.py` (ADK connection)
- **Endpoint:** `backend/app/api/v1/reasoning.py` (API route)

---

## 🚀 **Next: Try These Queries**

1. "What's the weather in Manali right now?"
2. "Plan a 5-day romantic trip to Kerala"
3. "Suggest adventure activities in Himachal"
4. "Create a budget itinerary for Goa under ₹25,000"
5. "Tell me about cultural festivals in Rajasthan"

The AI will use the ADK agents to fetch real-time data!

---

**Happy Chatting! 🎊**
