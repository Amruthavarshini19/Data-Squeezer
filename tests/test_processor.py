import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from edge.sensor_processor import SensorProcessor
import time

packets = []

def collect(packet, priority):
    packets.append((packet, priority))

def make_reading(temp=75, pres=100, vib=30, hum=55):
    return {"temperature": temp, "pressure": pres,
            "vibration": vib, "humidity": hum, "timestamp": time.time()}

def test_normal_batch():
    proc = SensorProcessor(on_packet=collect)
    packets.clear()
    for _ in range(20):
        proc.ingest(make_reading())
    assert len(packets) >= 1
    print("✅ test_normal_batch passed")

def test_anomaly_detected():
    proc = SensorProcessor(on_packet=collect)
    packets.clear()
    # Feed normal history first
    for _ in range(15):
        proc.ingest(make_reading())
    packets.clear()
    # Inject spike
    proc.ingest(make_reading(temp=999))
    anomaly_packets = [p for p, pri in packets if pri == 1]
    assert len(anomaly_packets) >= 1
    print("✅ test_anomaly_detected passed")

if __name__ == "__main__":
    test_normal_batch()
    test_anomaly_detected()
    print("\n✅ All processor tests passed!")