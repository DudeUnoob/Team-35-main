"""
Test script for WebSocket real-time notifications
Tests the Module 2B implementation
"""
import asyncio
import websockets
import json
from datetime import datetime


async def test_websocket_connection():
    """Test WebSocket connection and message receiving"""
    uri = "ws://localhost:8000/api/notifications/ws?client_id=test_client_1"

    print("Connecting to WebSocket server...")
    try:
        async with websockets.connect(uri) as websocket:
            print("✅ Connected to WebSocket server!")

            # Wait for connection confirmation
            message = await websocket.recv()
            data = json.loads(message)
            print(f"\n📨 Received connection confirmation:")
            print(json.dumps(data, indent=2))

            # Send a ping to test two-way communication
            print("\n📤 Sending ping...")
            ping_message = {
                "type": "ping",
                "timestamp": datetime.utcnow().isoformat()
            }
            await websocket.send(json.dumps(ping_message))

            # Wait for pong response
            pong = await asyncio.wait_for(websocket.recv(), timeout=5.0)
            pong_data = json.loads(pong)
            print(f"📨 Received pong:")
            print(json.dumps(pong_data, indent=2))

            # Listen for incoming notifications
            print("\n👂 Listening for policy alerts...")
            print("(Trigger a scrape or create an alert to test real-time notifications)")
            print("Press Ctrl+C to stop\n")

            try:
                while True:
                    message = await websocket.recv()
                    data = json.loads(message)

                    msg_type = data.get("type")

                    if msg_type == "policy_alert":
                        alert = data.get("data", {})
                        print(f"\n🚨 NEW POLICY ALERT RECEIVED!")
                        print(f"   Type: {alert.get('type')}")
                        print(f"   Title: {alert.get('title')}")
                        print(f"   Summary: {alert.get('summary')}")
                        print(f"   Category: {alert.get('category')}")
                        print(f"   Deadline: {alert.get('deadline')}")
                        print(f"   Actions: {alert.get('actions')}")
                        print(f"   Timestamp: {data.get('timestamp')}\n")

                    elif msg_type == "alert_update":
                        print(f"\n✏️  ALERT UPDATE RECEIVED!")
                        print(f"   Alert ID: {data.get('alert_id')}")
                        print(f"   Update Type: {data.get('update_type')}")
                        print(f"   Data: {data.get('data')}\n")

                    elif msg_type == "system":
                        print(f"\n💬 SYSTEM NOTIFICATION:")
                        print(json.dumps(data.get("data"), indent=2))

                    else:
                        print(f"\n📨 Received message: {msg_type}")
                        print(json.dumps(data, indent=2))

            except KeyboardInterrupt:
                print("\n\n👋 Disconnecting...")
                return

    except ConnectionRefusedError:
        print("❌ Error: Could not connect to WebSocket server.")
        print("   Make sure the FastAPI server is running on http://localhost:8000")
        print("   Run: cd backend && source venv/bin/activate && python -m uvicorn app.main:app --reload")
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    print("=" * 60)
    print("WebSocket Real-Time Notification Test")
    print("Module 2B - Staff Policy Dashboard")
    print("=" * 60)
    print()

    asyncio.run(test_websocket_connection())
