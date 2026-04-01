import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from edge.transmitter import Transmitter
from edge.compressor  import Compressor

def test_enqueue():
    tx = Transmitter()
    packet = {"sensors": {"temperature": {"mean": 75}}, "anomalies": [], "window_size": 20}
    before = tx.store.pending_count()
    tx.enqueue(packet, priority=5)
    after = tx.store.pending_count()
    assert after == before + 1
    print(f"✅ test_enqueue passed | queue size: {after}")

if __name__ == "__main__":
    test_enqueue()
    print("\n✅ All transmitter tests passed!")