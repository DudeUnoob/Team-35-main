"""
Real-Time Notification Routes
WebSocket endpoint for live policy alert notifications to frontend
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from app.services.notification_manager import get_notification_manager
import logging
import json

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/notifications", tags=["notifications"])


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, client_id: str = Query(None)):
    """
    WebSocket endpoint for real-time policy alert notifications

    Frontend connects to: ws://localhost:8000/api/notifications/ws?client_id=<optional_id>

    Message Types Received by Frontend:
    1. Connection confirmation:
       {
         "type": "connection",
         "status": "connected",
         "message": "Real-time notifications active",
         "timestamp": "2025-10-03T..."
       }

    2. New policy alert:
       {
         "type": "policy_alert",
         "data": {
           "id": "uuid",
           "type": "URGENT",
           "title": "New TX Mobile Health Permit Requirements",
           "summary": "...",
           "impact": "...",
           "actions": [...],
           "category": "mobile_health_ops",
           "deadline": "2025-12-31",
           ...
         },
         "timestamp": "2025-10-03T..."
       }

    3. Alert update (e.g., marked as handled):
       {
         "type": "alert_update",
         "alert_id": "uuid",
         "update_type": "handled",
         "data": {...},
         "timestamp": "2025-10-03T..."
       }

    4. System notifications:
       {
         "type": "system",
         "data": {...},
         "timestamp": "2025-10-03T..."
       }

    Usage in React/Vue frontend:
    ```javascript
    const ws = new WebSocket('ws://localhost:8000/api/notifications/ws');
    ws.onmessage = (event) => {
      const notification = JSON.parse(event.data);
      if (notification.type === 'policy_alert') {
        // Show toast/banner, update alert list, play sound, etc.
        console.log('New alert:', notification.data);
      }
    };
    ```
    """
    notification_manager = get_notification_manager()

    # Build client info metadata
    client_info = {"client_id": client_id} if client_id else {}

    # Connect the client
    await notification_manager.connect(websocket, client_info)

    # Send existing unhandled alerts to newly connected client
    from app.services.database import db_service
    try:
        recent_alerts = await db_service.get_alerts(handled=False, limit=50)
        for alert in recent_alerts:
            await notification_manager.send_personal_message(
                {
                    "type": "policy_alert",
                    "data": {
                        "id": alert.id,
                        "type": alert.type.value,
                        "title": alert.title,
                        "summary": alert.summary,
                        "impact": alert.impact,
                        "actions": alert.actions,
                        "category": alert.category.value,
                        "deadline": alert.deadline.isoformat() if alert.deadline else None,
                        "source_url": alert.source_url,
                        "handled": alert.handled,
                        "created_at": alert.created_at.isoformat()
                    },
                    "timestamp": alert.created_at.isoformat()
                },
                websocket
            )
        logger.info(f"Sent {len(recent_alerts)} existing alerts to new client")
    except Exception as e:
        logger.error(f"Failed to send existing alerts: {e}")

    try:
        # Keep connection alive and handle incoming messages (if any)
        while True:
            # Wait for messages from client (optional - can be used for client → server commands)
            data = await websocket.receive_text()

            try:
                message = json.loads(data)
                message_type = message.get("type")

                # Handle ping/pong for connection keepalive
                if message_type == "ping":
                    await notification_manager.send_personal_message(
                        {"type": "pong", "timestamp": message.get("timestamp")},
                        websocket
                    )

                # Handle other client commands (future expansion)
                elif message_type == "subscribe":
                    # Future: subscribe to specific alert types/categories
                    logger.info(f"Client {client_id} subscribed to: {message.get('filters')}")

                else:
                    logger.debug(f"Received message from client: {message_type}")

            except json.JSONDecodeError:
                logger.warning(f"Invalid JSON received from client: {data}")

    except WebSocketDisconnect:
        logger.info(f"Client {client_id} disconnected")
        notification_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        notification_manager.disconnect(websocket)


@router.get("/stats")
async def get_notification_stats():
    """
    Get real-time notification system statistics
    Shows how many clients are currently connected
    """
    notification_manager = get_notification_manager()
    return notification_manager.get_stats()
