import sys, os
import json
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from edge.compressor import Compressor

def test_roundtrip():
    original = {"temperature": {"mean": 75.3, "min": 70.1, "max": 80.2},
                "anomalies": [], "window_size": 20}
    compressed   = Compressor.compress(original)
    decompressed = Compressor.decompress(compressed)
    assert decompressed == original


def test_compression_ratio():
    large = {"values": [i for i in range(1000)]}
    compressed = Compressor.compress(large)
    assert len(compressed) < len(json.dumps(large).encode())

    print(f"✅ test_roundtrip passed | compressed to {len(compressed)} bytes")

if __name__ == "__main__":
    test_roundtrip()
    print("\n✅ All compressor tests passed!")