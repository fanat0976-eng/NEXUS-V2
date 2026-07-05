"""Network tool — IP, ping, ports."""
import subprocess
import socket


class NetworkTool:
    description = "Network operations: IP address, ping, open ports"

    def execute(self, action: str = "ip", **kwargs) -> dict:
        try:
            if action == "ip":
                hostname = socket.gethostname()
                ip = socket.gethostbyname(hostname)
                return {"status": "ok", "hostname": hostname, "ip": ip}

            elif action == "ping":
                host = kwargs.get("host", "8.8.8.8")
                result = subprocess.run(
                    ["powershell", "-NoProfile", "-Command", f"ping -n 3 {host}"],
                    capture_output=True, text=True, timeout=10, encoding="utf-8"
                )
                return {"status": "ok", "output": result.stdout[:500]}

            elif action == "wifi":
                result = subprocess.run(
                    ["powershell", "-NoProfile", "-Command", "netsh wlan show interfaces"],
                    capture_output=True, text=True, timeout=5, encoding="utf-8"
                )
                return {"status": "ok", "output": result.stdout[:500]}

            return {"status": "error", "error": f"Unknown action: {action}"}
        except Exception as e:
            return {"status": "error", "error": str(e)}
