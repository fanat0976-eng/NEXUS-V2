"""Tests for NEXUS tools — File, Bash, System."""
import pytest
import tempfile
import os
from nexus.tools.file_tools import FileTools
from nexus.tools.bash_tool import BashTool
from nexus.tools.system_tool import SystemTool


# === FileTools Tests ===

def test_file_read():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
        f.write("hello world")
        path = f.name
    try:
        ft = FileTools()
        result = ft.execute(action="read", path=path)
        assert result["status"] == "ok"
        assert result["content"] == "hello world"
    finally:
        os.unlink(path)


def test_file_write():
    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, "test.txt")
        ft = FileTools()
        result = ft.execute(action="write", path=path, content="test data")
        assert result["status"] == "ok"
        assert os.path.exists(path)
        assert open(path).read() == "test data"


def test_file_list():
    with tempfile.TemporaryDirectory() as td:
        os.makedirs(os.path.join(td, "subdir"))
        open(os.path.join(td, "file.txt"), "w").close()
        ft = FileTools()
        result = ft.execute(action="list", path=td)
        assert result["status"] == "ok"
        assert len(result["items"]) == 2


def test_file_search():
    with tempfile.TemporaryDirectory() as td:
        open(os.path.join(td, "test.py"), "w").close()
        open(os.path.join(td, "test.txt"), "w").close()
        ft = FileTools()
        result = ft.execute(action="search", path=td, pattern="*.py")
        assert result["status"] == "ok"
        assert len(result["results"]) == 1


def test_file_read_missing():
    ft = FileTools()
    result = ft.execute(action="read", path="/nonexistent/file.txt")
    assert result["status"] == "error"


def test_file_unknown_action():
    ft = FileTools()
    result = ft.execute(action="unknown")
    assert result["status"] == "error"


# === BashTool Tests ===

def test_bash_echo():
    bt = BashTool()
    result = bt.execute(command="echo hello")
    assert result["status"] == "ok"
    assert "hello" in result["stdout"]
    assert result["returncode"] == 0


def test_bash_error():
    bt = BashTool()
    result = bt.execute(command="exit 1")
    assert result["status"] == "ok"
    assert result["returncode"] == 1


def test_bash_timeout():
    bt = BashTool()
    result = bt.execute(command="ping -n 10 127.0.0.1", timeout=1)
    assert result["status"] == "error"
    assert "timed out" in result["error"].lower()


def test_bash_unknown_command():
    bt = BashTool()
    result = bt.execute(command="nonexistent_command_xyz")
    assert result["status"] in ("ok", "error")


# === SystemTool Tests ===

def test_system_info():
    st = SystemTool()
    result = st.execute(action="info")
    assert result["status"] == "ok"
    assert "cpu_percent" in result
    assert "ram_percent" in result
    assert "disk_free_gb" in result


def test_system_processes():
    st = SystemTool()
    result = st.execute(action="processes")
    assert result["status"] == "ok"
    assert isinstance(result["processes"], list)


def test_system_unknown():
    st = SystemTool()
    result = st.execute(action="unknown")
    assert result["status"] == "error"
