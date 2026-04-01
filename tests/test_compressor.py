import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from edge.compressor import Compressor

def test_roundtrip():
    original = {"temperature": {"mean": 75.3, "min": 70.1, "max": 80.2},
                "anomalies": [], "window_size": 20}
    compressed   = Compressor.compress(original)
    decompressed = Compressor.decompress(compressed)
    assert decompressed == original
    assert len(compressed) < len(str(original).encode())
    print(f"✅ test_roundtrip passed | compressed to {len(compressed)} bytes")

if __name__ == "__main__":
    test_roundtrip()
    print("\n✅ All compressor tests passed!")