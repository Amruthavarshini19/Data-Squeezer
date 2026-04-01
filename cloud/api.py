# cloud/api.py
import json
import time
import os
from collections import deque
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import lz4.frame

API_KEY = os.getenv("API_KEY", "supersecretkey123")

app = FastAPI(title="Data Squeezer — Cloud Receiver")

# In-memory ring buffer — last 200 packets
received = deque(maxlen=200)
stats = {
    "total_packets": 0,
    "total_anomalies": 0,
    "bytes_received": 0,
    "start_time": time.time(),
}

# ------------------------------------------------------------------ #
#  INGEST endpoint                                                     #
# ------------------------------------------------------------------ #
@app.post("/ingest")
async def ingest(request: Request):
    key = request.headers.get("X-API-Key", "")
    if key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API key")

    body = await request.body()
    stats["bytes_received"] += len(body)

    try:
        raw    = lz4.frame.decompress(body)
        packet = json.loads(raw.decode("utf-8"))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Decompress failed: {e}")

    packet["received_at"] = time.time()
    received.append(packet)

    stats["total_packets"]   += 1
    stats["total_anomalies"] += len(packet.get("anomalies", []))

    print(f"[CLOUD] ✅ packet #{stats['total_packets']} | anomalies={len(packet.get('anomalies',[]))}")
    return {"status": "ok", "packet_id": stats["total_packets"]}


# ------------------------------------------------------------------ #
#  API endpoints for dashboard                                         #
# ------------------------------------------------------------------ #
@app.get("/api/stats")
def get_stats():
    uptime = round(time.time() - stats["start_time"], 1)
    return {**stats, "uptime_seconds": uptime, "pending_packets": len(received)}

@app.get("/api/packets")
def get_packets(limit: int = 30):
    return list(received)[-limit:]

@app.get("/api/latest")
def get_latest():
    if not received:
        return {}
    return received[-1]

# ------------------------------------------------------------------ #
#  Serve dashboard                                                     #
# ------------------------------------------------------------------ #
@app.get("/", response_class=HTMLResponse)
async def dashboard():
    html_path = os.path.join(os.path.dirname(__file__), "dashboard.html")
    print(f"[DEBUG] Dashboard path: {html_path}, exists: {os.path.exists(html_path)}")
    if not os.path.exists(html_path):
        raise HTTPException(status_code=500, detail=f"Dashboard file not found: {html_path}")
    try:
        with open(html_path, "r", encoding="utf-8") as f:
            content = f.read()
            print(f"[DEBUG] Dashboard content length: {len(content)}")
            return content
    except Exception as e:
        print(f"[DEBUG] Dashboard read error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to load dashboard: {e}")

@app.get("/health")
def health_check():
    return {"status": "ok", "time": time.time()}