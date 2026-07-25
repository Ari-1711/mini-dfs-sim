import hashlib

def generate_checksum(data: bytes) -> str:
    """Menghasilkan hash SHA256 dari data (bytes)."""
    sha256_hash = hashlib.sha256()
    sha256_hash.update(data)
    return sha256_hash.hexdigest()

def verify_checksum(data: bytes, expected_checksum: str) -> bool:
    """Memverifikasi apakah checksum data sesuai dengan yang diharapkan."""
    return generate_checksum(data) == expected_checksum
