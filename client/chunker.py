import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def split_file(file_path: str) -> list:
    """Membaca file dan membaginya menjadi beberapa chunk (list of bytes)."""
    chunks = []
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File {file_path} not found")
        
    with open(file_path, "rb") as f:
        while True:
            data = f.read(config.CHUNK_SIZE)
            if not data:
                break
            chunks.append(data)
    return chunks

def merge_chunks(chunks: list, output_path: str):
    """Menggabungkan list of bytes menjadi satu file."""
    with open(output_path, "wb") as f:
        for chunk_data in chunks:
            f.write(chunk_data)
