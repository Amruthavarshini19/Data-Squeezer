# shared/config.py

SENSORS = ["temperature", "pressure", "vibration", "humidity"]

THRESHOLDS = {
    "temperature": {"min": 50, "max": 110},
    "pressure":    {"min": 80, "max": 130},
    "vibration":   {"min": 10, "max": 60},
    "humidity":    {"min": 20, "max": 90},
}

ANOMALY_ZSCORE     = 2.5       # Z-score threshold for anomaly
WINDOW_SIZE        = 20        # Readings per compression window
DELTA_TOLERANCE    = 0.5       # Skip transmission if change < this
TRANSMIT_INTERVAL  = 2.0       # Seconds between transmissions
BACKOFF_MAX        = 30.0      # Max retry backoff in seconds
PRIORITY_HIGH      = 1         # Anomaly packets
PRIORITY_NORMAL    = 5         # Regular compressed packets
CLOUD_PORT         = 8000
EDGE_DB_PATH       = "data/edge_buffer.db"
```

---

## `requirements.txt`
```
fastapi
uvicorn[standard]
lz4
httpx
python-dotenv
aiofiles
numpy
```

---

## `.env`
```
CLOUD_URL=http://localhost:8000
API_KEY=supersecretkey123