# edge/sensor_processor.py
import numpy as np
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from shared.config import SENSORS, THRESHOLDS, ANOMALY_ZSCORE, WINDOW_SIZE, DELTA_TOLERANCE

class SensorProcessor:
    def __init__(self, on_packet):
        """
        on_packet: callback(packet_dict, priority)
        Called whenever a batch is ready or anomaly is detected.
        """
        self.on_packet   = on_packet
        self.window      = []           # rolling buffer of raw readings
        self.history     = {s: [] for s in SENSORS}   # for Z-score
        self.last_sent   = {s: None for s in SENSORS}  # for delta encoding

    # ------------------------------------------------------------------ #
    #  PUBLIC: feed one raw reading                                        #
    # ------------------------------------------------------------------ #
    def ingest(self, reading: dict):
        anomalies = self._check_anomalies(reading)

        if anomalies:
            packet = self._make_packet([reading], anomalies=anomalies)
            self.on_packet(packet, priority=1)   # HIGH priority

        self.window.append(reading)
        self._update_history(reading)

        if len(self.window) >= WINDOW_SIZE:
            packet = self._make_packet(self.window)
            self.on_packet(packet, priority=5)   # NORMAL priority
            self.window.clear()

    # ------------------------------------------------------------------ #
    #  ANOMALY DETECTION  (Z-score + hard threshold)                      #
    # ------------------------------------------------------------------ #
    def _check_anomalies(self, reading):
        found = []
        for s in SENSORS:
            val = reading.get(s)
            if val is None:
                continue

            # Hard threshold check
            lo, hi = THRESHOLDS[s]["min"], THRESHOLDS[s]["max"]
            if val < lo or val > hi:
                found.append({"sensor": s, "value": val, "reason": "threshold"})
                continue

            # Z-score check (need at least 10 samples)
            hist = self.history[s]
            if len(hist) >= 10:
                mean = np.mean(hist[-50:])
                std  = np.std(hist[-50:])
                if std > 0 and abs((val - mean) / std) > ANOMALY_ZSCORE:
                    found.append({"sensor": s, "value": val, "reason": "zscore"})

        return found

    # ------------------------------------------------------------------ #
    #  DELTA ENCODING  — only include sensor if it changed enough         #
    # ------------------------------------------------------------------ #
    def _delta_encode(self, summary: dict) -> dict:
        encoded = {}
        for s in SENSORS:
            mean_val = summary.get(s, {}).get("mean")
            if mean_val is None:
                continue
            last = self.last_sent.get(s)
            if last is None or abs(mean_val - last) >= DELTA_TOLERANCE:
                encoded[s] = summary[s]
                self.last_sent[s] = mean_val
        return encoded

    # ------------------------------------------------------------------ #
    #  BUILD PACKET                                                        #
    # ------------------------------------------------------------------ #
    def _make_packet(self, readings: list, anomalies=None) -> dict:
        import time
        summary = {}
        for s in SENSORS:
            vals = [r[s] for r in readings if s in r]
            if vals:
                summary[s] = {
                    "mean":  round(float(np.mean(vals)), 3),
                    "min":   round(float(np.min(vals)),  3),
                    "max":   round(float(np.max(vals)),  3),
                    "std":   round(float(np.std(vals)),  3),
                    "count": len(vals),
                }

        encoded = self._delta_encode(summary)

        packet = {
            "timestamp":         round(time.time(), 3),
            "window_size":       len(readings),
            "sensors":           encoded,
            "anomalies":         anomalies or [],
            "compression_ratio": f"{len(readings)}:1",
        }
        return packet

    # ------------------------------------------------------------------ #
    #  HISTORY UPDATE                                                      #
    # ------------------------------------------------------------------ #
    def _update_history(self, reading):
        for s in SENSORS:
            if s in reading:
                self.history[s].append(reading[s])
                if len(self.history[s]) > 200:
                    self.history[s].pop(0)