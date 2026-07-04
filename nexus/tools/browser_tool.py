"""Browser tool — open URLs and fetch content."""
import webbrowser


class BrowserTool:
    description = "Open URLs in browser, fetch web content"

    def execute(self, action: str = "open", url: str = "", **kwargs) -> dict:
        try:
            if action == "open":
                webbrowser.open(url)
                return {"status": "ok", "message": f"Opened {url}"}
            elif action == "fetch":
                import httpx
                resp = httpx.get(url, timeout=10, follow_redirects=True)
                content = resp.text[:5000]
                return {"status": "ok", "content": content, "status_code": resp.status_code}
            return {"status": "error", "error": f"Unknown action: {action}"}
        except Exception as e:
            return {"status": "error", "error": str(e)}
