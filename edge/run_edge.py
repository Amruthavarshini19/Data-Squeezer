# edge/run_edge.py
import threading
import sys
import os
from dotenv import load_dotenv

load_dotenv()
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from edge.simulator    import SensorSimulator
from edge.sensor_processor import SensorProcessor
from edge.transmitter  import Transmitter

def main():
    print("=" * 50)
    print("  EDGE NODE — Data Squeezer")
    print("=" * 50)

    tx = Transmitter()

    def on_packet(packet, priority):
        label = "🚨 ANOMALY" if priority == 1 else "📦 batch"
        print(f"\n[PROC] {label} | window={packet['window_size']} | anomalies={len(packet['anomalies'])}")
        tx.enqueue(packet, priority)

    processor = SensorProcessor(on_packet=on_packet)
    sim       = SensorSimulator()

    # Thread 1 — transmitter (sends queued packets to cloud)
    t1 = threading.Thread(target=tx.run, daemon=True)
    t1.start()

    # Thread 2 — sensor stream (blocks forever)
    try:
        sim.stream(callback=processor.ingest, hz=10)
    except KeyboardInterrupt:
        print("\n[EDGE] Shutting down.")

if __name__ == "__main__":
    main()