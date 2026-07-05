"""Clipboard tool — copy/paste text."""
import subprocess


class ClipboardTool:
    description = "Copy text to clipboard or paste from clipboard"

    def execute(self, action: str = "paste", text: str = "", **kwargs) -> dict:
        try:
            if action == "copy":
                # Copy text to clipboard using PowerShell
                process = subprocess.Popen(
                    ["powershell", "-NoProfile", "-Command", f"Set-Clipboard -Value '{text}'"],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE
                )
                process.wait(timeout=5)
                return {"status": "ok", "message": f"Copied to clipboard: {text[:50]}"}

            elif action == "paste":
                # Read from clipboard
                result = subprocess.run(
                    ["powershell", "-NoProfile", "-Command", "Get-Clipboard"],
                    capture_output=True, text=True, timeout=5, encoding="utf-8"
                )
                content = result.stdout.strip()
                return {"status": "ok", "content": content}

            return {"status": "error", "error": f"Unknown action: {action}"}
        except Exception as e:
            return {"status": "error", "error": str(e)}
