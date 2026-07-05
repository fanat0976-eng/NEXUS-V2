"""System monitor — tracks CPU, RAM, disk usage."""
import time
import threading
import psutil


class SystemMonitor:
    """Monitors system resources and emits alerts."""

    def __init__(self, interval: float = 10.0, cpu_threshold: float = 90.0, ram_threshold: float = 85.0):
        self.interval = interval
        self.cpu_threshold = cpu_threshold
        self.ram_threshold = ram_threshold
        self._running = False
        self._last_cpu = 0
        self._last_ram = 0
        self._alerts = []

    def start(self):
        self._running = True
        threading.Thread(target=self._loop, daemon=True).start()

    def stop(self):
        self._running = False

    def _loop(self):
        while self._running:
            time.sleep(self.interval)
            self._check()

    def _check(self):
        cpu = psutil.cpu_percent(interval=0.5)
        ram = psutil.virtual_memory()

        # Alert on high CPU
        if cpu > self.cpu_threshold and self._last_cpu <= self.cpu_threshold:
            self._alerts.append(f"High CPU: {cpu}%")

        # Alert on high RAM
        if ram.percent > self.ram_threshold and self._last_ram <= self.ram_threshold:
            self._alerts.append(f"High RAM: {ram.percent}%")

        self._last_cpu = cpu
        self._last_ram = ram.percent

    def get_alerts(self) -> list:
        alerts = self._alerts.copy()
        self._alerts.clear()
        return alerts

    def get_stats(self) -> dict:
        cpu = psutil.cpu_percent(interval=0.5)
        ram = psutil.virtual_memory()
        disk = psutil.disk_usage("C:\\")
        return {
            "cpu_percent": cpu,
            "ram_percent": ram.percent,
            "ram_used_gb": round(ram.used / (1024**3), 1),
            "disk_free_gb": round(disk.free / (1024**3), 1),
        }
