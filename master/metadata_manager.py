import json
import os
from typing import Dict, List, Optional

class MetadataManager:
    def __init__(self, storage_file: str = "metadata.json"):
        self.storage_file = storage_file
        # State in-memory
        # Format files: {"filename": {"owner": "user", "chunks": ["chunk_id_1", "chunk_id_2"]}}
        self.files: Dict[str, dict] = {}
        # Format chunks: {"chunk_id": ["node_1", "node_2"]}
        self.chunks: Dict[str, List[str]] = {}
        # Format nodes: {"node_id": {"url": "http://node1:8001", "last_heartbeat": timestamp}}
        self.nodes: Dict[str, dict] = {}
        
        self.load_metadata()

    def load_metadata(self):
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, 'r') as f:
                    data = json.load(f)
                    self.files = data.get('files', {})
                    self.chunks = data.get('chunks', {})
            except Exception as e:
                print(f"Error loading metadata: {e}")

    def save_metadata(self):
        data = {
            "files": self.files,
            "chunks": self.chunks
        }
        try:
            with open(self.storage_file, 'w') as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f"Error saving metadata: {e}")

    def add_file(self, filename: str, file_id: str, owner: str, size: int, nodes: List[str], replica: int, permission: str, timestamp: str, chunk_ids: List[str]):
        self.files[filename] = {
            "id": file_id,
            "filename": filename,
            "owner": owner,
            "size": size,
            "node": nodes,
            "replica": replica,
            "permission": permission,
            "timestamp": timestamp,
            "chunks": chunk_ids
        }
        self.save_metadata()

    def get_file(self, filename: str) -> Optional[dict]:
        return self.files.get(filename)

    def list_files(self) -> List[str]:
        return list(self.files.keys())

    def add_chunk_location(self, chunk_id: str, node_id: str):
        if chunk_id not in self.chunks:
            self.chunks[chunk_id] = []
        if node_id not in self.chunks[chunk_id]:
            self.chunks[chunk_id].append(node_id)
        self.save_metadata()

    def get_chunk_locations(self, chunk_id: str) -> List[str]:
        return self.chunks.get(chunk_id, [])

    def register_node(self, node_id: str, url: str):
        import time
        self.nodes[node_id] = {
            "url": url,
            "last_heartbeat": time.time()
        }
        print(f"Node {node_id} registered with URL {url}")

    def get_active_nodes(self) -> List[dict]:
        import time
        active = []
        current_time = time.time()
        for node_id, info in self.nodes.items():
            # Anggap node mati jika tidak ada heartbeat selama > 30 detik
            if current_time - info["last_heartbeat"] < 30:
                info_copy = info.copy()
                info_copy["id"] = node_id
                active.append(info_copy)
        return active
