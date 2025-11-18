# Module 2B: Staff Policy Dashboard - Real-Time Notifications ✅

## Implementation Summary

Successfully implemented real-time WebSocket notification system for instant policy alert delivery to frontend clients.

---

## Architecture

### 1. **WebSocket Manager** (`app/services/notification_manager.py`)
- Singleton service managing all active WebSocket connections
- Broadcasts policy alerts to all connected clients instantly
- Handles connection lifecycle (connect, disconnect, keepalive)
- Supports targeted updates (e.g., alert marked as handled)

**Key Features:**
- Real-time broadcasting to multiple clients
- Automatic cleanup of disconnected clients
- Connection metadata tracking
- Statistics endpoint for monitoring

### 2. **Notification Routes** (`app/routes/notifications.py`)
- WebSocket endpoint: `ws://localhost:8000/api/notifications/ws`
- Stats endpoint: `GET /api/notifications/stats`
- Handles client ping/pong for connection keepalive
- Optional client_id parameter for tracking

### 3. **Integration Points**

**Scraper Worker** (`app/workers/scraper_worker.py`):
- Automatically broadcasts new policy alerts when created
- Sends real-time notifications immediately after LLM analysis

**Policy Routes** (`app/routes/policy.py`):
- Broadcasts alert updates when marked as handled
- Notifies all clients of status changes

---

## Message Types

### 1. Connection Confirmation
```json
{
  "type": "connection",
  "status": "connected",
  "message": "Real-time notifications active",
  "timestamp": "2025-10-03T20:00:00.000Z"
}
```

### 2. New Policy Alert
```json
{
  "type": "policy_alert",
  "data": {
    "id": "uuid",
    "type": "URGENT",
    "title": "New TX Mobile Health Permit Requirements",
    "summary": "Annual inspection now required for mobile units",
    "impact": "Vehicle Cardi V must comply by Dec 31, 2025",
    "actions": [
      "Schedule inspection",
      "Budget $500",
      "Update insurance"
    ],
    "category": "mobile_health_ops",
    "deadline": "2025-12-31",
    "source_url": "https://...",
    "handled": false,
    "created_at": "2025-10-03T..."
  },
  "timestamp": "2025-10-03T..."
}
```

### 3. Alert Update
```json
{
  "type": "alert_update",
  "alert_id": "uuid",
  "update_type": "handled",
  "data": {
    "id": "uuid",
    "handled": true,
    "updated_at": "2025-10-03T..."
  },
  "timestamp": "2025-10-03T..."
}
```

### 4. System Notifications
```json
{
  "type": "system",
  "data": {
    "message": "Policy monitoring job completed"
  },
  "timestamp": "2025-10-03T..."
}
```

---

## Frontend Integration Guide

### React/Next.js Example

```jsx
import { useEffect, useState } from 'react';

function PolicyDashboard() {
  const [alerts, setAlerts] = useState([]);
  const [ws, setWs] = useState(null);

  useEffect(() => {
    // Connect to WebSocket
    const websocket = new WebSocket('ws://localhost:8000/api/notifications/ws?client_id=frontend_1');

    websocket.onopen = () => {
      console.log('✅ Connected to policy alerts');
    };

    websocket.onmessage = (event) => {
      const notification = JSON.parse(event.data);

      if (notification.type === 'policy_alert') {
        // New alert received
        const alert = notification.data;

        // Add to alerts list
        setAlerts(prev => [alert, ...prev]);

        // Show toast notification
        showToast(alert.type, alert.title);

        // Play sound for urgent alerts
        if (alert.type === 'URGENT') {
          playAlertSound();
        }
      }
      else if (notification.type === 'alert_update') {
        // Alert was updated (e.g., marked as handled)
        setAlerts(prev => prev.map(a =>
          a.id === notification.alert_id
            ? { ...a, ...notification.data }
            : a
        ));
      }
    };

    websocket.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    websocket.onclose = () => {
      console.log('Disconnected from policy alerts');
      // Implement reconnection logic
      setTimeout(() => {
        // Reconnect
      }, 5000);
    };

    setWs(websocket);

    // Cleanup
    return () => {
      websocket.close();
    };
  }, []);

  // Send keepalive ping every 30 seconds
  useEffect(() => {
    if (!ws) return;

    const interval = setInterval(() => {
      ws.send(JSON.stringify({
        type: 'ping',
        timestamp: new Date().toISOString()
      }));
    }, 30000);

    return () => clearInterval(interval);
  }, [ws]);

  return (
    <div className="policy-dashboard">
      <h1>Policy Alerts ({alerts.length})</h1>

      {alerts.map(alert => (
        <AlertCard key={alert.id} alert={alert} />
      ))}
    </div>
  );
}

function AlertCard({ alert }) {
  const urgencyColors = {
    URGENT: 'bg-red-100 border-red-500',
    MONITOR: 'bg-yellow-100 border-yellow-500',
    FYI: 'bg-green-100 border-green-500'
  };

  return (
    <div className={`border-l-4 p-4 mb-4 ${urgencyColors[alert.type]}`}>
      <div className="flex justify-between">
        <div>
          <span className="font-bold text-sm">{alert.type}</span>
          <h3 className="text-lg font-semibold">{alert.title}</h3>
        </div>
        {alert.deadline && (
          <span className="text-sm">Due: {alert.deadline}</span>
        )}
      </div>

      <p className="mt-2">{alert.summary}</p>

      {alert.impact && (
        <div className="mt-2 text-sm">
          <strong>Impact:</strong> {alert.impact}
        </div>
      )}

      {alert.actions && alert.actions.length > 0 && (
        <div className="mt-2">
          <strong className="text-sm">Actions Required:</strong>
          <ul className="list-disc pl-5 mt-1">
            {alert.actions.map((action, i) => (
              <li key={i} className="text-sm">{action}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="mt-4 flex gap-2">
        <button
          onClick={() => markAsHandled(alert.id)}
          className="btn btn-primary"
        >
          Mark Handled
        </button>
        <button className="btn btn-secondary">
          View Details
        </button>
      </div>
    </div>
  );
}

async function markAsHandled(alertId) {
  await fetch(`http://localhost:8000/api/policy/alerts/${alertId}/handle`, {
    method: 'PUT'
  });
  // Update will be received via WebSocket
}

function showToast(type, message) {
  // Implement toast notification
  console.log(`🔔 [${type}] ${message}`);
}

function playAlertSound() {
  // Play notification sound for urgent alerts
  const audio = new Audio('/alert-sound.mp3');
  audio.play();
}
```

### Vue.js Example

```vue
<template>
  <div class="policy-dashboard">
    <h1>Policy Alerts ({{ alerts.length }})</h1>

    <div
      v-for="alert in alerts"
      :key="alert.id"
      :class="['alert-card', `alert-${alert.type.toLowerCase()}`]"
    >
      <div class="alert-header">
        <span class="badge">{{ alert.type }}</span>
        <h3>{{ alert.title }}</h3>
        <span v-if="alert.deadline">Due: {{ alert.deadline }}</span>
      </div>

      <p>{{ alert.summary }}</p>

      <div v-if="alert.impact">
        <strong>Impact:</strong> {{ alert.impact }}
      </div>

      <ul v-if="alert.actions?.length">
        <li v-for="(action, i) in alert.actions" :key="i">
          {{ action }}
        </li>
      </ul>

      <button @click="markAsHandled(alert.id)">Mark Handled</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';

const alerts = ref([]);
let ws = null;

onMounted(() => {
  ws = new WebSocket('ws://localhost:8000/api/notifications/ws');

  ws.onmessage = (event) => {
    const notification = JSON.parse(event.data);

    if (notification.type === 'policy_alert') {
      alerts.value.unshift(notification.data);

      // Show notification
      if ('Notification' in window && Notification.permission === 'granted') {
        new Notification(notification.data.title, {
          body: notification.data.summary,
          icon: '/logo.png'
        });
      }
    }
  };
});

onUnmounted(() => {
  ws?.close();
});

async function markAsHandled(alertId) {
  await fetch(`http://localhost:8000/api/policy/alerts/${alertId}/handle`, {
    method: 'PUT'
  });
}
</script>
```

---

## Testing

### Test Script
Run the test script to verify WebSocket functionality:

```bash
cd backend
source venv/bin/activate
python test_notifications.py
```

### Manual Testing

1. **Connect WebSocket in browser console:**
```javascript
const ws = new WebSocket('ws://localhost:8000/api/notifications/ws');
ws.onmessage = (e) => console.log(JSON.parse(e.data));
```

2. **Trigger a policy scrape:**
```bash
curl -X POST http://localhost:8000/api/policy/scrape/trigger
```

3. **Mark an alert as handled:**
```bash
curl -X PUT http://localhost:8000/api/policy/alerts/<alert_id>/handle
```

### Check Stats
```bash
curl http://localhost:8000/api/notifications/stats
# Returns: {"active_connections": 1, "metadata_tracked": 1}
```

---

## API Endpoints

### WebSocket
- `ws://localhost:8000/api/notifications/ws?client_id=<optional>`
  - Real-time policy alert notifications
  - Supports ping/pong keepalive

### HTTP
- `GET /api/notifications/stats`
  - Returns active connection count

---

## Features Implemented

✅ Real-time WebSocket notifications
✅ Multi-client broadcast support
✅ Automatic connection management
✅ Alert type filtering (URGENT, MONITOR, FYI)
✅ Alert update notifications (handled status)
✅ Ping/pong keepalive support
✅ Connection statistics endpoint
✅ Integration with scraper worker
✅ Integration with policy routes
✅ Frontend examples (React, Vue)
✅ Test script included

---

## Next Steps for Frontend Team

1. **Implement WebSocket client** in your frontend framework
2. **Design alert UI components** with urgency indicators (🔴 URGENT, 🟡 MONITOR, 🟢 FYI)
3. **Add toast notifications** for new alerts
4. **Implement sound alerts** for urgent policy changes
5. **Add browser notifications** (optional, requires permission)
6. **Create dashboard filters** by category, urgency, handled status
7. **Add "Mark as Handled" action** with confirmation
8. **Implement alert detail modal** with full policy text and actions
9. **Add calendar integration** for deadlines
10. **Create alert feed** with real-time updates

---

## Production Considerations

1. **Reconnection Logic**: Implement exponential backoff for reconnections
2. **Authentication**: Add JWT token to WebSocket connection for secure access
3. **Rate Limiting**: Prevent abuse of WebSocket connections
4. **Load Balancing**: Use Redis pub/sub for multi-server WebSocket scaling
5. **Monitoring**: Track connection counts, message delivery rates
6. **Error Handling**: Graceful degradation if WebSocket fails (fallback to polling)

---

## Module Status

**Module 2B: Staff Policy Dashboard - COMPLETE ✅**

The real-time notification system is fully functional and ready for frontend integration. All policy alerts are now broadcast instantly to connected clients via WebSocket.
