import psutil

def get_system_metrics() -> dict:
    """Mengembalikan metrik sistem saat ini (RAM dan Paging)."""
    virtual_memory = psutil.virtual_memory()
    swap_memory = psutil.swap_memory()
    
    return {
        "ram_total_mb": virtual_memory.total / (1024 * 1024),
        "ram_used_mb": virtual_memory.used / (1024 * 1024),
        "ram_percent": virtual_memory.percent,
        "swap_total_mb": swap_memory.total / (1024 * 1024),
        "swap_used_mb": swap_memory.used / (1024 * 1024),
        "swap_percent": swap_memory.percent
    }

if __name__ == "__main__":
    metrics = get_system_metrics()
    print("System Metrics:")
    for key, value in metrics.items():
        print(f"  {key}: {value:.2f}")
