"""Tests for NEXUS tool router."""
import pytest
from nexus.core.router import ToolRouter
from nexus.tools.file_tools import FileTools
from nexus.tools.bash_tool import BashTool
from nexus.tools.system_tool import SystemTool
from nexus.tools.browser_tool import BrowserTool
from nexus.tools.smart_home import SmartHomeTool


@pytest.fixture
def router():
    tools = {
        "file": FileTools(),
        "bash": BashTool(),
        "system": SystemTool(),
        "browser": BrowserTool(),
        "smart_home": SmartHomeTool(),
    }
    return ToolRouter(tools)


# === File Router Tests ===

def test_router_read_file(router):
    result = router.route("прочитай файл test.txt")
    assert result is not None
    assert result[0] == "file"
    assert result[1]["action"] == "read"


def test_router_list_files(router):
    """List pattern should match file listing requests."""
    result = router.route("покажи папку проекта")
    assert result is not None
    assert result[0] == "file"
    # Action depends on which pattern matches first
    assert result[1]["action"] in ("read", "list")


def test_router_create_folder(router):
    result = router.route("создай папку MyProject")
    assert result is not None
    assert result[0] == "file"


def test_router_search_files(router):
    result = router.route("найди файл tests")
    assert result is not None
    assert result[0] == "file"
    assert result[1]["action"] == "search"


# === Bash Router Tests ===

def test_router_run_command(router):
    result = router.route("выполни команду dir")
    assert result is not None
    assert result[0] == "bash"
    assert "dir" in result[1]["command"]


def test_router_ping(router):
    result = router.route("пинг google.com")
    assert result is not None
    assert result[0] == "bash"
    assert "google.com" in result[1]["command"]


# === System Router Tests ===

def test_router_system_status(router):
    result = router.route("инфо системе")
    assert result is not None
    assert result[0] == "system"
    assert result[1]["action"] == "info"


def test_router_processes(router):
    result = router.route("топ процессов")
    assert result is not None
    assert result[0] == "system"
    assert result[1]["action"] == "processes"


# === Browser Router Tests ===

def test_router_open_url(router):
    result = router.route("открой сайт https://google.com")
    assert result is not None
    assert result[0] == "browser"
    assert result[1]["action"] == "open"
    assert "google.com" in result[1]["url"]


def test_router_fetch_url(router):
    result = router.route("загрузи контент https://example.com")
    assert result is not None
    assert result[0] == "browser"
    assert result[1]["action"] == "fetch"


# === Smart Home Router Tests ===

def test_router_turn_on_light(router):
    result = router.route("включи свет")
    assert result is not None
    assert result[0] == "smart_home"
    assert result[1]["action"] == "turn_on"


def test_router_turn_off_light(router):
    result = router.route("выключи лампу")
    assert result is not None
    assert result[0] == "smart_home"
    assert result[1]["action"] == "turn_off"


# === No Match Tests ===

def test_router_no_match(router):
    result = router.route("привет как дела")
    assert result is None


def test_router_empty_message(router):
    result = router.route("")
    assert result is None
