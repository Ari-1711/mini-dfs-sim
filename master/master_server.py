from fastapi import FastAPI, HTTPException, Header, Depends
from pydantic import BaseModel
from typing import List
import random
import os
import sys

# Tambahkan root path ke sys.path untuk import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from metadata_manager import MetadataManager

app = FastAPI(title="DFS Master Server")
metadata = MetadataManager()

def verify_api_key(api_key: str = Header(...)):
    if api_key != config.API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return api_key

class NodeRegistration(BaseModel):
    node_id: str
    url: str

class FileUploadRequest(BaseModel):
    file_id: str
    filename: str
    owner: str
    size: int
    replica: int
    permission: str
    timestamp: str
    chunk_ids: List[str]

class ChunkLocationUpdate(BaseModel):
    chunk_id: str
    node_id: str

@app.post("/register_node")
def register_node(data: NodeRegistration):
    metadata.register_node(data.node_id, data.url)
    return {"message": "Node registered successfully"}

@app.post("/heartbeat")
def heartbeat(data: NodeRegistration):
    metadata.register_node(data.node_id, data.url)
    return {"message": "Heartbeat received"}

@app.post("/upload_file", dependencies=[Depends(verify_api_key)])
def request_upload(data: FileUploadRequest):
    if metadata.get_file(data.filename):
        raise HTTPException(status_code=400, detail="File already exists")
    
    active_nodes = metadata.get_active_nodes()
    if not active_nodes:
        raise HTTPException(status_code=500, detail="No active storage nodes available")
    
    # Pilih node untuk setiap chunk berdasarkan REPLICATION_FACTOR
    chunk_allocation = {}
    selected_node_names = set()
    for chunk_id in data.chunk_ids:
        replication_count = min(data.replica, len(active_nodes))
        selected_nodes = random.sample(active_nodes, replication_count)
        for node in selected_nodes:
            selected_node_names.add(node["id"])
        chunk_allocation[chunk_id] = [node["url"] for node in selected_nodes]
    
    metadata.add_file(
        filename=data.filename,
        file_id=data.file_id,
        owner=data.owner,
        size=data.size,
        nodes=list(selected_node_names),
        replica=data.replica,
        permission=data.permission,
        timestamp=data.timestamp,
        chunk_ids=data.chunk_ids
    )
    
    return {"message": "File registered", "chunk_allocation": chunk_allocation}

@app.post("/update_chunk_location")
def update_chunk_location(data: ChunkLocationUpdate):
    # Endpoint ini dipanggil oleh storage node setelah berhasil menyimpan chunk
    metadata.add_chunk_location(data.chunk_id, data.node_id)
    return {"message": "Chunk location updated"}

@app.get("/download_file/{filename}", dependencies=[Depends(verify_api_key)])
def request_download(filename: str):
    file_info = metadata.get_file(filename)
    if not file_info:
        raise HTTPException(status_code=404, detail="File not found")
    
    chunk_locations = {}
    active_nodes = {node["id"]: node["url"] for node in metadata.get_active_nodes()}
    
    for chunk_id in file_info["chunks"]:
        locations = metadata.get_chunk_locations(chunk_id)
        # Filter hanya node yang aktif
        valid_locations = [active_nodes[node_id] for node_id in locations if node_id in active_nodes]
        if not valid_locations:
            raise HTTPException(status_code=500, detail=f"No active nodes contain chunk {chunk_id}")
        chunk_locations[chunk_id] = valid_locations
        
    return {"filename": filename, "chunk_locations": chunk_locations}

@app.get("/list_files", dependencies=[Depends(verify_api_key)])
def list_files():
    files = metadata.list_files()
    return {"files": files}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
