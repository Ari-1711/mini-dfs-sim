import os

# Ukuran setiap chunk file dalam Bytes (Default 1 MB)
CHUNK_SIZE = 1024 * 1024 

# Jumlah replikasi data ke berbagai node
REPLICATION_FACTOR = int(os.environ.get("REPLICATION_FACTOR", 2))

# URL Master
MASTER_URL = os.environ.get("MASTER_URL", "http://master:8000")

# Daftar Storage Node default (bisa dioverride melalui penemuan dinamis di master)
STORAGE_NODES = [
    "http://node1:8001",
    "http://node2:8002",
    "http://node3:8003"
]

# Konstanta Autentikasi (API Key sederhana)
API_KEY = "super_secret_dfs_key_2026"
