"""Test real web search."""
from nexus.tools.browser_tool import BrowserTool

bt = BrowserTool()

print("=== Test: Web Search ===")
r = bt.execute(action="search", query="ударные беспилотники модели")
print(f"Status: {r['status']}")
content = r.get("content", "")
print(f"Content ({len(content)} chars):")
print(content[:800])
print(f"\nCount: {r.get('count', 0)}")
