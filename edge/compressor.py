# edge/compressor.py
import lz4.frame
import json

class Compressor:
    @staticmethod
    def compress(packet: dict) -> bytes:
        raw = json.dumps(packet).encode("utf-8")
        compressed = lz4.frame.compress(raw)
        ratio = len(raw) / max(len(compressed), 1)
        print(f"  [LZ4] {len(raw)}B → {len(compressed)}B  (ratio {ratio:.2f}x)")
        return compressed

    @staticmethod
    def decompress(data: bytes) -> dict:
        raw = lz4.frame.decompress(data)
        return json.loads(raw.decode("utf-8"))