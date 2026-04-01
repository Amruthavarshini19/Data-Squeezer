# edge/transmitter.py
import time
import httpx
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from shared.config import TRANSMIT_INTERVAL, BACKOFF_MAX
from edge.local_store import LocalStore
from edge.compressor import Compressor

CLOUD_URL = os.getenv("CLOUD_URL", "http://localhost:8000")
API_KEY   = os.getenv("API_KEY",   "supersecretkey123")

class Transmitter:
    def __init__(self):
        self.store   = LocalStore()
        self.backoff = TRANSMIT_INTERVAL
        self.stats   = {"sent": 0, "failed": 0, "bytes_sent": 0}

    def enqueue(self, packet: dict, priority: int):
        compressed = Compressor.compress(packet)
        self.store.push(compressed, priority)
        print(f"  [STORE] queued priority={priority} | pending={self.store.pending_count()}")

    def run(self):
        print("[TX] Transmitter started")
        while True:
            row = self.store.pop_next()
            if row is None:
                time.sleep(TRANSMIT_INTERVAL)
                continue

            row_id, payload = row
            success = self._send(payload)

            if success:
                self.store.mark_sent(row_id)
                self.store.cleanup_old()
                self.backoff = TRANSMIT_INTERVAL   # reset
                self.stats["sent"] += 1
                self.stats["bytes_sent"] += len(payload)
                print(f"  [TX] ✅ sent | total={self.stats['sent']} | bytes={self.stats['bytes_sent']}")
            else:
                self.stats["failed"] += 1
                print(f"  [TX] ❌ failed (attempt {self.stats['failed']}) retrying in {self.backoff}s")
                time.sleep(self.backoff)
                self.backoff = min(self.backoff * 2, BACKOFF_MAX)

    def _send(self, payload: bytes) -> bool:
        try:
            resp = httpx.post(
                f"{CLOUD_URL}/ingest",
                content=payload,
                headers={
                    "Content-Type": "application/octet-stream",
                    "X-API-Key":    API_KEY,
                },
                timeout=10.0,
            )
            return resp.status_code == 200
        except Exception as e:
            print(f"  [TX] connection error: {e}")
            return False