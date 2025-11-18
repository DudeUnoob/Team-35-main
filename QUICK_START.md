# 🚀 Quick Start - Real-Time Notification System

## 30-Second Setup

### 1. Start Backend
```bash
cd backend
source venv/bin/activate
python -m uvicorn app.main:app --reload
```
**Runs on**: http://localhost:8000

### 2. Start Frontend
```bash
cd frontend
npm run dev
```
**Runs on**: http://localhost:8080

### 3. Open Browser
Navigate to: **http://localhost:8080**

You should see:
- ✅ Green dot on notification bell = Connected
- ✅ Console: `✅ WebSocket connected`

### 4. Test It!
```bash
# Create a test alert
python test_notification_flow.py --urgent
```

**What happens:**
1. 🔴 Toast appears (bottom-right)
2. 🔔 Bell badge shows "1"
3. 📄 Alert in `/notifications` page
4. 🔊 Beep sound plays

---

## Features

✅ **Toast Notifications** - On every page
✅ **Notification Bell** - With unread badge
✅ **Notifications Page** - Full history at `/notifications`
✅ **Real-Time** - Instant WebSocket updates
✅ **Persistent** - Saved to localStorage
✅ **Sound Alerts** - For urgent notifications
✅ **Auto-Reconnect** - Resilient to disconnects

---

## Key Endpoints

- **Frontend**: http://localhost:8080
- **Backend API**: http://localhost:8000/docs
- **WebSocket**: ws://localhost:8000/api/notifications/ws
- **Health Check**: http://localhost:8000/health
- **Connection Stats**: http://localhost:8000/api/notifications/stats

---

## Testing

```bash
# Single urgent alert
python test_notification_flow.py --urgent

# All 3 types (URGENT, MONITOR, FYI)
python test_notification_flow.py --all

# Trigger scraper
curl -X POST http://localhost:8000/api/policy/scrape/trigger
```

---

## Troubleshooting

**WebSocket won't connect?**
- Check backend is running: `curl http://localhost:8000/health`
- Look for green dot on notification bell

**Notifications not showing?**
- Check browser console for errors
- Verify WebSocket connection (Network tab → WS)

**Need help?**
- See: `NOTIFICATION_SYSTEM_README.md` (full guide)
- See: `IMPLEMENTATION_SUMMARY.md` (technical details)

---

## File Structure

```
Team-35/
├── backend/
│   ├── app/
│   │   ├── services/
│   │   │   └── notification_manager.py   ← WebSocket manager
│   │   ├── routes/
│   │   │   ├── notifications.py          ← WebSocket endpoint
│   │   │   └── policy.py                 ← Updated with broadcasts
│   │   └── workers/
│   │       └── scraper_worker.py         ← Updated with broadcasts
│   └── MODULE_2B_IMPLEMENTATION.md       ← Backend guide
├── frontend/
│   ├── src/
│   │   ├── contexts/
│   │   │   └── NotificationContext.tsx   ← Global state
│   │   ├── components/
│   │   │   └── dashboard/
│   │   │       └── NotificationBell.tsx  ← Bell component
│   │   ├── pages/
│   │   │   └── Notifications.tsx         ← Notifications page
│   │   └── App.tsx                       ← Updated with provider
│   └── NOTIFICATION_SYSTEM_COMPLETE.md   ← Frontend guide
├── test_notification_flow.py             ← Test script
├── NOTIFICATION_SYSTEM_README.md         ← Complete guide
├── IMPLEMENTATION_SUMMARY.md             ← Technical summary
└── QUICK_START.md                        ← This file!
```

---

**Status**: ✅ Ready to use!
