import threading
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from storage import (
    ensure_dirs, list_gestures, delete_gesture,
    get_mapping, save_mapping, get_settings, save_settings
)
from trainer import train_model
from gesture_service import GestureService

app = FastAPI()
ensure_dirs()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

service = GestureService()
ws_clients = set()
service_thread = None

def broadcast(event):
    dead = []
    for ws in ws_clients:
        try:
            ws.send_json(event)
        except:
            dead.append(ws)
    for ws in dead:
        ws_clients.remove(ws)

@app.get("/api/gestures")
def api_gestures():
    return {"gestures": list_gestures()}

@app.delete("/api/gestures/{label}")
def api_delete_gesture(label: str):
    delete_gesture(label)
    return {"ok": True}

@app.get("/api/mapping")
def api_get_mapping():
    return get_mapping()

@app.post("/api/mapping")
def api_save_mapping(mapping: dict):
    save_mapping(mapping)
    return {"ok": True}

@app.get("/api/settings")
def api_get_settings():
    return get_settings()

@app.post("/api/settings")
def api_save_settings(settings: dict):
    save_settings(settings)
    return {"ok": True}

@app.post("/api/train")
def api_train():
    result = train_model()
    return {"ok": True, "result": result}

@app.post("/api/service/start")
def api_start_service():
    global service_thread
    if service_thread and service_thread.is_alive():
        return {"ok": True, "running": True}
    def run():
        service.start_loop(broadcast)
    service_thread = threading.Thread(target=run, daemon=True)
    service_thread.start()
    return {"ok": True, "running": True}

@app.post("/api/service/stop")
def api_stop_service():
    service.stop()
    return {"ok": True}

@app.post("/api/service/pause")
def api_pause_service():
    paused = service.toggle_pause()
    return {"ok": True, "paused": paused}

@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    ws_clients.add(ws)
    await ws.send_json({"type": "hello", "message": "connected"})
    try:
        while True:
            await ws.receive_text()
    except:
        if ws in ws_clients:
            ws_clients.remove(ws)
