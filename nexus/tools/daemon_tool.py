"""Daemon tool — system monitoring and alerts."""
import time
import threading
import psutil


class DaemonTool:
    """System monitoring daemon — tracks CPU, RAM, disk, alerts."""

    def __init__(self):
        self._running = False
        self._alerts = []
        self._last_cpu = 0
        self._last_ram = 0
        self._monitor_thread = None

    def start_monitor(self, interval: int = 10):
        """Start background monitoring."""
        if self._running:
            return "Monitor already running"
        self._running = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop, args=(interval,), daemon=True)
        self._monitor_thread.start()
        return f"Monitor started (checking every {interval}s)"

    def stop_monitor(self):
        """Stop monitoring."""
        self._running = False
        return "Monitor stopped"

    def get_stats(self) -> dict:
        """Get current system stats."""
        cpu = psutil.cpu_percent(interval=0.5)
        ram = psutil.virtual_memory()
        disk = psutil.disk_usage("C:\\")
        return {
            "cpu_percent": cpu,
            "ram_percent": ram.percent,
            "ram_used_gb": round(ram.used / (1024**3), 1),
            "ram_total_gb": round(ram.total / (1024**3), 1),
            "disk_free_gb": round(disk.free / (1024**3), 1),
            "disk_total_gb": round(disk.total / (1024**3), 1),
        }

    def get_alerts(self) -> list:
        """Get and clear alerts."""
        alerts = self._alerts.copy()
        self._alerts.clear()
        return alerts

    def _monitor_loop(self, interval: int):
        """Background monitoring loop."""
        while self._running:
            time.sleep(interval)
            try:
                cpu = psutil.cpu_percent(interval=0.5)
                ram = psutil.virtual_memory()

                if cpu > 90 and self._last_cpu <= 90:
                    self._alerts.append(f"High CPU: {cpu}%")
                if ram.percent > 85 and self._last_ram <= 85:
                    self._alerts.append(f"High RAM: {ram.percent}%")

                self._last_cpu = cpu
                self._last_ram = ram.percent
            except Exception:
                pass

    def execute(self, action: str = "stats", **kwargs) -> dict:
        """Execute daemon action."""
        try:
            if action == "stats":
                return {"status": "ok", **self.get_stats()}

            elif action == "start":
                interval = kwargs.get("interval", 10)
                msg = self.start_monitor(interval)
                return {"status": "ok", "message": msg}

            elif action == "stop":
                msg = self.stop_monitor()
                return {"status": "ok", "message": msg}

            elif action == "alerts":
                alerts = self.get_alerts()
                return {"status": "ok", "alerts": alerts, "count": len(alerts)}

            elif action == "processes":
                procs = []
                for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
                    info = p.info
                    if info["cpu_percent"] and info["cpu_percent"] > 1:
                        procs.append(info)
                procs.sort(key=lambda x: x["cpu_percent"], reverse=True)
                return {"status": "ok", "processes": procs[:15]}

            return {"status": "error", "error": f"Unknown action: {action}"}
        except Exception as e:
            return {"status": "error", "error": str(e)}
