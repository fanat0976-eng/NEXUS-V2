"""Browser tool — real web search and URL fetch."""
import re
import urllib.parse
import httpx


class BrowserTool:
    description = "Search the web (DuckDuckGo) or fetch URL content"

    def execute(self, action: str = "search", **kwargs) -> dict:
        try:
            if action == "search":
                query = kwargs.get("query", "")
                if not query:
                    return {"status": "error", "error": "No query provided"}
                return self._search_web(query)

            elif action == "fetch":
                url = kwargs.get("url", "")
                if not url:
                    return {"status": "error", "error": "No URL provided"}
                return self._fetch_url(url)

            elif action == "open":
                import webbrowser
                url = kwargs.get("url", "")
                webbrowser.open(url)
                return {"status": "ok", "message": f"Opened: {url}"}

            return {"status": "error", "error": f"Unknown action: {action}"}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def _search_web(self, query: str) -> dict:
        """Real web search via DuckDuckGo HTML."""
        try:
            resp = httpx.get(
                "https://html.duckduckgo.com/html/",
                params={"q": query},
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) NEXUS/2.0"},
                timeout=15,
                follow_redirects=True,
            )
            text = resp.text

            results = []
            # Primary pattern
            pattern = r'<a[^>]+class="result__a"[^>]*href="([^"]+)"[^>]*>([^<]+)</a>'
            matches = re.findall(pattern, text)

            for url, title in matches[:5]:
                if "uddg=" in url:
                    parsed = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
                    url = parsed.get("uddg", [url])[0]
                results.append({"title": title.strip(), "url": url})

            # Fallback pattern
            if not results:
                pattern2 = r'<a[^>]+href="(https?://[^"]+)"[^>]*>([^<]{10,})</a>'
                matches2 = re.findall(pattern2, text)
                for url, title in matches2[:5]:
                    if "duckduckgo" not in url:
                        results.append({"title": title.strip(), "url": url})

            if results:
                output = f"Search results for: {query}\n\n"
                for i, r in enumerate(results, 1):
                    output += f"{i}. {r['title']}\n   {r['url']}\n\n"
                return {"status": "ok", "content": output, "count": len(results)}
            else:
                return {"status": "ok", "content": f"No results found for: {query}"}

        except Exception as e:
            return {"status": "error", "error": str(e)}

    def _fetch_url(self, url: str) -> dict:
        """Fetch URL content."""
        try:
            resp = httpx.get(
                url,
                headers={"User-Agent": "Mozilla/5.0 NEXUS/2.0"},
                timeout=15,
                follow_redirects=True,
            )
            text = resp.text
            # Clean HTML
            text = re.sub(r"<script[^>]*>.*?</script>", "", text, flags=re.DOTALL)
            text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.DOTALL)
            text = re.sub(r"<[^>]+>", " ", text)
            text = re.sub(r"\s+", " ", text).strip()
            return {"status": "ok", "content": text[:5000]}
        except Exception as e:
            return {"status": "error", "error": str(e)}
