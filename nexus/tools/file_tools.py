"""File tools — read, write, list, search."""
import os
from pathlib import Path


class FileTools:
    description = "File operations: read, write, list, search files"

    def execute(self, action: str = "read", path: str = "", content: str = "", pattern: str = "") -> dict:
        try:
            if action == "read":
                return {"status": "ok", "content": Path(path).read_text(encoding="utf-8")}
            elif action == "write":
                Path(path).parent.mkdir(parents=True, exist_ok=True)
                Path(path).write_text(content, encoding="utf-8")
                return {"status": "ok", "message": f"Written to {path}"}
            elif action == "list":
                p = Path(path) if path else Path.cwd()
                items = [{"name": f.name, "is_dir": f.is_dir()} for f in sorted(p.iterdir())]
                return {"status": "ok", "items": items}
            elif action == "search":
                results = []
                for f in Path(path).rglob(pattern if pattern else "*"):
                    if f.is_file():
                        results.append(str(f))
                return {"status": "ok", "results": results[:50]}
            return {"status": "error", "error": f"Unknown action: {action}"}
        except Exception as e:
            return {"status": "error", "error": str(e)}
