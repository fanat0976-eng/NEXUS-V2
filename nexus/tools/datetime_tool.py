"""DateTime tool — current time, date, timezone."""
import time
from datetime import datetime


class DateTimeTool:
    description = "Get current date, time, or formatted datetime"

    def execute(self, action: str = "now", format: str = "", **kwargs) -> dict:
        try:
            now = datetime.now()

            if action == "now":
                return {
                    "status": "ok",
                    "datetime": now.strftime("%Y-%m-%d %H:%M:%S"),
                    "date": now.strftime("%Y-%m-%d"),
                    "time": now.strftime("%H:%M:%S"),
                    "weekday": now.strftime("%A"),
                }

            elif action == "timestamp":
                return {"status": "ok", "timestamp": int(time.time())}

            elif action == "format":
                if format:
                    return {"status": "ok", "formatted": now.strftime(format)}
                return {"status": "ok", "formatted": now.strftime("%Y-%m-%d %H:%M:%S")}

            return {"status": "error", "error": f"Unknown action: {action}"}
        except Exception as e:
            return {"status": "error", "error": str(e)}
