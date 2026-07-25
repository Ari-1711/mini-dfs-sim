import argparse
import os
import sys
import uuid
import requests
import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from chunker import split_file, merge_chunks
from utils.security import verify_checksum

MASTER_URL = os.environ.get("MASTER_URL", config.MASTER_URL)
HEADERS = {"api-key": config.API_KEY}

def upload_file(filepath: str, owner: str = "default_user"):
    if not os.path.exists(filepath):
        print(f"Error: File {filepath} not found.")
        return

    filename = os.path.basename(filepath)
    print(f"Starting upload for {filename}...")

    # 1. Split file into chunks
    chunks_data = split_file(filepath)
    num_chunks = len(chunks_data)
    
    # 2. Generate unique chunk IDs
    file_uuid = str(uuid.uuid4())[:8]
    chunk_ids = [f"{filename}_{file_uuid}_part{i}" for i in range(num_chunks)]

    # 3. Request upload to master
    file_size = os.path.getsize(filepath)
    payload = {
        "file_id": str(uuid.uuid4())[:8],
        "filename": filename,
        "owner": owner,
        "size": file_size,
        "replica": config.REPLICATION_FACTOR,
        "permission": "rw-r--r--",
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "chunk_ids": chunk_ids
    }
    
    try:
        res = requests.post(f"{MASTER_URL}/upload_file", json=payload, headers=HEADERS)
        if res.status_code != 200:
            print(f"Master rejected upload: {res.json()}")
            return
            
        data = res.json()
        chunk_allocation = data.get("chunk_allocation", {})
        
        # 4. Upload chunks to storage nodes
        for i, chunk_id in enumerate(chunk_ids):
            chunk_bytes = chunks_data[i]
            target_nodes = chunk_allocation.get(chunk_id, [])
            
            for node_url in target_nodes:
                try:
                    files = {"file": (chunk_id, chunk_bytes)}
                    upload_res = requests.post(f"{node_url}/upload_chunk/{chunk_id}", files=files)
                    if upload_res.status_code == 200:
                        print(f"Successfully uploaded {chunk_id} to {node_url}")
                    else:
                        print(f"Failed to upload {chunk_id} to {node_url}: {upload_res.text}")
                except Exception as e:
                    print(f"Error connecting to {node_url}: {e}")

        print(f"Upload complete for {filename}.")
        
    except Exception as e:
        print(f"Error during upload: {e}")

def download_file(filename: str, output_path: str = None, output_dir: str = "."):
    print(f"Starting download for {filename}...")
    
    # 1. Request file info from master
    try:
        res = requests.get(f"{MASTER_URL}/download_file/{filename}", headers=HEADERS)
        if res.status_code != 200:
            print(f"Master error: {res.json()}")
            return
            
        data = res.json()
        chunk_locations = data.get("chunk_locations", {})
        
        if not chunk_locations:
            print("No chunks found for file.")
            return

        # 2. Download chunks
        downloaded_chunks = []
        # Mengurutkan berdasarkan ID part secara leksikografis (atau bisa ambil dari master berurutan)
        # Asumsi chunk_ids formatnya ..._part0, ..._part1
        sorted_chunk_ids = sorted(chunk_locations.keys(), key=lambda x: int(x.split('_part')[-1]))
        
        for chunk_id in sorted_chunk_ids:
            nodes = chunk_locations[chunk_id]
            chunk_data = None
            
            for node_url in nodes:
                try:
                    download_res = requests.get(f"{node_url}/download_chunk/{chunk_id}")
                    if download_res.status_code == 200:
                        chunk_data = download_res.content
                        print(f"Downloaded {chunk_id} from {node_url}")
                        break
                except Exception as e:
                    print(f"Failed to download {chunk_id} from {node_url}: {e}")
            
            if chunk_data is None:
                print(f"Error: Could not download {chunk_id} from any node!")
                return
                
            downloaded_chunks.append(chunk_data)

        # 3. Merge chunks
        if output_path:
            final_path = output_path
        else:
            final_path = os.path.join(output_dir, filename)
        merge_chunks(downloaded_chunks, final_path)
        print(f"Download complete. File saved to {final_path}")

    except Exception as e:
        print(f"Error during download: {e}")

def list_files():
    try:
        res = requests.get(f"{MASTER_URL}/list_files", headers=HEADERS)
        if res.status_code == 200:
            files = res.json().get("files", [])
            print("Files in DFS:")
            for f in files:
                print(f" - {f}")
        else:
            print(f"Error listing files: {res.json()}")
    except Exception as e:
        print(f"Error contacting master: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Mini DFS Client CLI")
    subparsers = parser.add_subparsers(dest="command")

    upload_parser = subparsers.add_parser("upload", help="Upload a file to DFS")
    upload_parser.add_argument("filepath", type=str, help="Path to local file")

    download_parser = subparsers.add_parser("download", help="Download a file from DFS")
    download_parser.add_argument("filename", type=str, help="Name of file in DFS")
    download_parser.add_argument("output_path", type=str, nargs='?', default=None, help="Optional output filename or path")
    download_parser.add_argument("--output", type=str, default=".", help="Output directory")

    list_parser = subparsers.add_parser("list", help="List all files in DFS")

    args = parser.parse_args()

    if args.command == "upload":
        upload_file(args.filepath)
    elif args.command == "download":
        download_file(args.filename, args.output_path, args.output)
    elif args.command == "list":
        list_files()
    else:
        parser.print_help()
