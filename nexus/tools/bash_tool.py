"""Bash tool — execute system commands."""
import subprocess


class BashTool:
    description = "Execute shell commands (PowerShell on Windows)"

    def execute(self, command: str = "", timeout: int = 30) -> dict:
        try:
            # Use PowerShell with UTF-8 encoding for proper Cyrillic support
            result = subprocess.run(
                ["powershell", "-NoProfile", "-Command", f"chcp 65001 >$null; {command}"],
                capture_output=True, text=True, timeout=timeout, encoding="utf-8"
            )
            return {
                "status": "ok",
                "stdout": result.stdout[:5000],
                "stderr": result.stderr[:2000],
                "returncode": result.returncode,
            }
        except subprocess.TimeoutExpired:
            return {"status": "error", "error": f"Command timed out after {timeout}s"}
        except Exception as e:
            return {"status": "error", "error": str(e)}
