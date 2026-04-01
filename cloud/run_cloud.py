# cloud/run_cloud.py
import os
import sys
from dotenv import load_dotenv

load_dotenv()
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import uvicorn

if __name__ == "__main__":
    cloud_port = int(os.getenv("CLOUD_PORT", "8001"))
    print("=" * 50)
    print("  CLOUD SERVER — Data Squeezer Receiver")
    print(f"  Dashboard → http://localhost:{cloud_port}")
    print("=" * 50)
    uvicorn.run("cloud.api:app", host="0.0.0.0", port=cloud_port, reload=False)