from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
import os
import sys
import threading
import time
import requests

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from utils.security import generate_checksum

app = FastAPI()

NODE_ID = os.environ.get("NODE_ID", "node1")
NODE_PORT = int(os.environ.get("NODE_PORT", 8001))
DATA_DIR = "/app/data"
MASTER_URL = os.environ.get("MASTER_URL", config.MASTER_URL)
NODE_URL = f"http://{NODE_ID}:{NODE_PORT}"

# Pastikan direktori data ada
os.makedirs(DATA_DIR, exist_ok=True)

def heartbeat_worker():
    """Mengirim heartbeat ke master secara periodik."""
    while True:
        try:
            payload = {"node_id": NODE_ID, "url": NODE_URL}
            requests.post(f"{MASTER_URL}/heartbeat", json=payload, timeout=5)
        except Exception as e:
            print(f"[{NODE_ID}] Error sending heartbeat: {e}")
        time.sleep(10)

@app.on_event("startup")
def startup_event():
    print(f"[{NODE_ID}] Starting up. Data dir: {DATA_DIR}")
    # Start heartbeat thread
    thread = threading.Thread(target=heartbeat_worker, daemon=True)
    thread.start()

@app.post("/upload_chunk/{chunk_id}")
async def upload_chunk(chunk_id: str, file: UploadFile = File(...)):
    file_path = os.path.join(DATA_DIR, chunk_id)
    try:
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
            
        # Hitung checksum
        checksum = generate_checksum(content)
        
        # Laporkan ke master bahwa chunk berhasil disimpan
        payload = {"chunk_id": chunk_id, "node_id": NODE_ID}
        requests.post(f"{MASTER_URL}/update_chunk_location", json=payload, timeout=5)
        
        return {"message": "Chunk saved successfully", "chunk_id": chunk_id, "checksum": checksum}
    except Exception as e:
        print(f"Error saving chunk {chunk_id}: {e}")
        raise HTTPException(status_code=500, detail="Error saving chunk")

@app.get("/download_chunk/{chunk_id}")
def download_chunk(chunk_id: str):
    file_path = os.path.join(DATA_DIR, chunk_id)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Chunk not found")
    
    return FileResponse(file_path)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=NODE_PORT)
