"""System tool — CPU, RAM, disk info."""
import psutil


class SystemTool:
    description = "System information: CPU, RAM, disk, processes"

    def execute(self, action: str = "info") -> dict:
        try:
            if action == "info":
                cpu = psutil.cpu_percent(interval=0.5)
                ram = psutil.virtual_memory()
                disk = psutil.disk_usage("C:\\")
                return {
                    "status": "ok",
                    "cpu_percent": cpu,
                    "ram_used_gb": round(ram.used / (1024**3), 1),
                    "ram_total_gb": round(ram.total / (1024**3), 1),
                    "ram_percent": ram.percent,
                    "disk_free_gb": round(disk.free / (1024**3), 1),
                    "disk_percent": disk.percent,
                }
            elif action == "processes":
                procs = []
                for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
                    info = p.info
                    if info["cpu_percent"] and info["cpu_percent"] > 1:
                        procs.append(info)
                procs.sort(key=lambda x: x["cpu_percent"], reverse=True)
                return {"status": "ok", "processes": procs[:10]}
            return {"status": "error", "error": f"Unknown action: {action}"}
        except Exception as e:
            return {"status": "error", "error": str(e)}
