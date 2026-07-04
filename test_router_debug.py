"""Debug router patterns."""
import sys
sys.path.insert(0, '.')
from nexus.core.router import ToolRouter
from nexus.tools.file_tools import FileTools

tools = {"file": FileTools()}
router = ToolRouter(tools)

tests = [
    "ls directory",
    "show files",
    "покажи файлы",
    "list files",
    "список файлов",
    "покажи папку",
]
for msg in tests:
    result = router.route(msg)
    if result:
        print(f"{msg!r} -> {result[0]}, action={result[1].get('action', '?')}")
    else:
        print(f"{msg!r} -> None")
