# edge/simulator.py
import random
import time
import math
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from shared.config import SENSORS, THRESHOLDS

class SensorSimulator:
    def __init__(self):
        self.t = 0
        # Base values near middle of each sensor's range
        self.bases = {
            "temperature": 75.0,
            "pressure":    100.0,
            "vibration":   30.0,
            "humidity":    55.0,
        }
        self.anomaly_counter = 0

    def read(self):
        self.t += 1
        self.anomaly_counter += 1
        readings = {}

        for sensor in SENSORS:
            base  = self.bases[sensor]
            noise = random.gauss(0, 2)
            drift = 3 * math.sin(self.t / 30)  # slow sine wave
            value = round(base + noise + drift, 3)

            # Inject a spike every ~100 readings
            if self.anomaly_counter >= 100 and sensor == "temperature":
                value = round(base + random.uniform(40, 60), 3)
                self.anomaly_counter = 0
                print(f"  [SIM] ⚡ Injected spike: {sensor}={value}")

            readings[sensor] = value

        readings["timestamp"] = round(time.time(), 3)
        return readings

    def stream(self, callback, hz=10):
        """Continuously call callback with new readings at given Hz."""
        interval = 1.0 / hz
        print(f"[SIM] Streaming {len(SENSORS)} sensors at {hz} Hz")
        while True:
            readings = self.read()
            callback(readings)
            time.sleep(interval)