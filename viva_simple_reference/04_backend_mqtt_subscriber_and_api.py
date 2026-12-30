"""
============================================================================
4. FASTAPI BACKEND + MQTT SUBSCRIBER + REST API + WEBSOCKET (SIMPLE)
============================================================================
Server: Uvicorn running FastAPI on http://0.0.0.0:8000
Real files: backend/app/main.py, mqtt_service.py, hazard_engine.py, routers/
"""

import asyncio
import json
import paho.mqtt.client as mqtt
from fastapi import FastAPI, WebSocket

app = FastAPI(title="SAFEGUARD SENTINEL-X (Simple Viva Reference)")
connected_dashboards: list[WebSocket] = []


# --- A. MQTT SUBSCRIBER (Mosquitto -> Backend -> PostgreSQL + WebSocket) ---
def on_connect(client, userdata, flags, reason_code, properties=None):
    # Subscribe to all ESP32 telemetry & alert topics
    client.subscribe([("safeguard/+/telemetry", 1), ("safeguard/+/alerts", 1)])


def on_message(client, userdata, msg):
    data = json.loads(msg.payload.decode("utf-8"))
    print(f"MQTT received on {msg.topic}: {data}")
    # 1. Real backend calls hazard_engine.process_telemetry(db, data) -> INSERT INTO sensor_readings
    # 2. Real backend pushes live JSON to all open React Dashboards via WebSocket:
    #    await ws_manager.broadcast("telemetry", data)


def start_mqtt():
    client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
    client.username_pw_set("backend_service", "change_this_mqtt_password")
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect_async("127.0.0.1", 1883)
    client.loop_start()


# --- B. REST API ENDPOINTS (Frontend / Mobile App -> Backend -> PostgreSQL) ---
@app.get("/api/health")
async def health():
    return {"status": "ok", "broker": "127.0.0.1:1883", "database": "postgresql://127.0.0.1:5432"}


@app.get("/api/telemetry/latest")
async def latest_telemetry():
    # Real endpoint in backend/app/routers/telemetry_router.py runs:
    # SELECT * FROM sensor_readings ORDER BY recorded_at DESC LIMIT 1
    return {"device_id": "device01", "note": "Returns latest row from PostgreSQL"}


# --- C. WEBSOCKET STREAM (Backend -> React Dashboard in Real Time) ---
@app.websocket("/ws/live")
async def websocket_live(ws: WebSocket):
    await ws.accept()
    connected_dashboards.append(ws)
    try:
        while True:
            msg = await ws.receive_text()
            if msg == "ping":
                await ws.send_text('{"type":"pong"}')
    except Exception:
        connected_dashboards.remove(ws)
