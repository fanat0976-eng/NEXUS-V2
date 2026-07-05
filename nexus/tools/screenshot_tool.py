"""Screenshot tool — capture screen."""
import base64
import time
from pathlib import Path


class ScreenshotTool:
    description = "Take a screenshot and save to file"

    def execute(self, action: str = "capture", path: str = "", **kwargs) -> dict:
        try:
            import cv2
            import numpy as np
            import mss

            with mss.mss() as sct:
                monitor = sct.monitors[1]  # Primary monitor
                screenshot = sct.grab(monitor)
                img = cv2.cvtColor(
                    cv2.cvtColor(np.array(screenshot), cv2.COLOR_BGRA2BGR),
                    cv2.COLOR_BGR2RGB,
                )

                if not path:
                    path = str(Path.home() / "Desktop" / f"screenshot_{int(time.time())}.jpg")

                Path(path).parent.mkdir(parents=True, exist_ok=True)
                cv2.imwrite(path, img)

                return {"status": "ok", "message": f"Screenshot saved: {path}", "path": path}

        except ImportError:
            return {"status": "error", "error": "opencv-python and mss required: pip install opencv-python mss"}
        except Exception as e:
            return {"status": "error", "error": str(e)}
