import psutil
import time
import os

def get_stats():
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    processes = len(psutil.pids())
    return cpu, ram, disk, processes

while True:
    cpu, ram, disk, processes = get_stats()
    os.system("clear")
    print("=== SYSTEM MONITOR ===")
    print(f"CPU usage : {cpu}%")
    print(f"RAM       : {ram.used / 1024**3:.2f} GB / {ram.total / 1024**3:.2f} GB ({ram.percent}%)")
    print(f"Disk      : {disk.used / 1024**3:.2f} GB / {disk.total / 1024**3:.2f} GB ({disk.percent}%)")
    print(f"Processes : {processes}")
    print("\nPress Ctrl+C to stop")
    time.sleep(1)
