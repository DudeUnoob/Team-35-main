"""
WebSocket Notification Manager for Real-Time Policy Alerts
Manages WebSocket connections and broadcasts policy alert notifications to connected frontend clients
"""
from typing import Set, Dict, List
from fastapi import WebSocket, WebSocketDisconnect
import logging
import json
from datetime import datetime

logger = logging.getLogger(__name__)


class NotificationManager:
    """
    Manages WebSocket connections for real-time policy alert notifications
    Broadcasts alerts to all connected frontend clients instantly
    """

    def __init__(self):
        # Set of active WebSocket connections
        self.active_connections: Set[WebSocket] = set()
        # Track connection metadata (optional for future enhancements)
        self.connection_metadata: Dict[WebSocket, dict] = {}
        logger.info("NotificationManager initialized")

    async def connect(self, websocket: WebSocket, client_info: dict = None):
        """
        Accept and register a new WebSocket connection

        Args:
            websocket: The WebSocket connection to register
            client_info: Optional metadata about the client (user_id, session_id, etc.)
        """
        await websocket.accept()
        self.active_connections.add(websocket)

        if client_info:
            self.connection_metadata[websocket] = client_info

        logger.info(f"New WebSocket connection established. Total connections: {len(self.active_connections)}")

        # Send initial connection confirmation
        await self.send_personal_message(
            {
                "type": "connection",
                "status": "connected",
                "message": "Real-time notifications active",
                "timestamp": datetime.utcnow().isoformat()
            },
            websocket
        )

    def disconnect(self, websocket: WebSocket):
        """
        Remove a WebSocket connection from active connections

        Args:
            websocket: The WebSocket connection to remove
        """
        self.active_connections.discard(websocket)
        self.connection_metadata.pop(websocket, None)
        logger.info(f"WebSocket connection closed. Total connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """
        Send a message to a specific WebSocket connection

        Args:
            message: Dictionary to send as JSON
            websocket: Target WebSocket connection
        """
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending personal message: {e}")
            self.disconnect(websocket)

    async def broadcast_alert(self, alert_data: dict):
        """
        Broadcast a policy alert to all connected clients
        This is the primary method called when new policy alerts are created

        Args:
            alert_data: Policy alert data to broadcast (should match PolicyAlert model)
        """
        if not self.active_connections:
            logger.debug("No active connections to broadcast to")
            return

        # Format notification message
        notification = {
            "type": "policy_alert",
            "data": alert_data,
            "timestamp": datetime.utcnow().isoformat()
        }

        logger.info(f"Broadcasting alert to {len(self.active_connections)} connections: {alert_data.get('title', 'Unknown')}")

        # Broadcast to all connections
        disconnected = set()
        for connection in self.active_connections:
            try:
                await connection.send_json(notification)
            except WebSocketDisconnect:
                logger.warning("WebSocket disconnected during broadcast")
                disconnected.add(connection)
            except Exception as e:
                logger.error(f"Error broadcasting to connection: {e}")
                disconnected.add(connection)

        # Clean up disconnected clients
        for connection in disconnected:
            self.disconnect(connection)

    async def broadcast_notification(self, notification_type: str, data: dict):
        """
        Broadcast a generic notification to all connected clients

        Args:
            notification_type: Type of notification (e.g., "system", "update", "info")
            data: Notification payload
        """
        if not self.active_connections:
            return

        notification = {
            "type": notification_type,
            "data": data,
            "timestamp": datetime.utcnow().isoformat()
        }

        logger.info(f"Broadcasting {notification_type} notification to {len(self.active_connections)} connections")

        disconnected = set()
        for connection in self.active_connections:
            try:
                await connection.send_json(notification)
            except Exception as e:
                logger.error(f"Error broadcasting notification: {e}")
                disconnected.add(connection)

        for connection in disconnected:
            self.disconnect(connection)

    async def send_alert_update(self, alert_id: str, update_type: str, data: dict):
        """
        Broadcast an update about an existing alert (e.g., marked as handled)

        Args:
            alert_id: ID of the alert being updated
            update_type: Type of update (e.g., "handled", "deleted", "modified")
            data: Update payload
        """
        notification = {
            "type": "alert_update",
            "alert_id": alert_id,
            "update_type": update_type,
            "data": data,
            "timestamp": datetime.utcnow().isoformat()
        }

        disconnected = set()
        for connection in self.active_connections:
            try:
                await connection.send_json(notification)
            except Exception as e:
                logger.error(f"Error sending alert update: {e}")
                disconnected.add(connection)

        for connection in disconnected:
            self.disconnect(connection)

    def get_connection_count(self) -> int:
        """Get the number of active WebSocket connections"""
        return len(self.active_connections)

    def get_stats(self) -> dict:
        """Get notification manager statistics"""
        return {
            "active_connections": len(self.active_connections),
            "metadata_tracked": len(self.connection_metadata)
        }


# Global singleton instance
notification_manager = NotificationManager()


def get_notification_manager() -> NotificationManager:
    """Get the global notification manager instance"""
    return notification_manager
