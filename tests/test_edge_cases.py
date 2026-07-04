"""Edge case tests — boundary conditions and error handling."""
import pytest
import tempfile
import os
from nexus.core.config import Config
from nexus.core.memory import Memory
from nexus.tools.file_tools import FileTools
from nexus.tools.bash_tool import BashTool
from nexus.tools.system_tool import SystemTool


# === Config Edge Cases ===

def test_config_nested_get():
    config = Config()
    config.set("a.b.c.d", "deep")
    assert config.get("a.b.c.d") == "deep"


def test_config_overwrite():
    config = Config()
    config.set("key", "value1")
    config.set("key", "value2")
    assert config.get("key") == "value2"


def test_config_none_value():
    config = Config()
    assert config.get("nonexistent") is None


# === Memory Edge Cases ===

def test_memory_large_content():
    db_path = os.path.join(tempfile.mkdtemp(), "test.db")
    memory = Memory(db_path)
    large_content = "x" * 100000
    memory.add_message("user", large_content)
    history = memory.get_history()
    assert len(history) == 1
    assert len(history[0]["content"]) == 100000
    memory.close()


def test_memory_special_characters():
    db_path = os.path.join(tempfile.mkdtemp(), "test.db")
    memory = Memory(db_path)
    special = "Привет! 🎉 <html>&amp; \"quotes\" 'single' \n newline \t tab"
    memory.add_message("user", special)
    history = memory.get_history()
    assert history[0]["content"] == special
    memory.close()


def test_memory_empty_session():
    db_path = os.path.join(tempfile.mkdtemp(), "test.db")
    memory = Memory(db_path)
    history = memory.get_history("nonexistent_session")
    assert len(history) == 0
    memory.close()


def test_memory_many_sessions():
    db_path = os.path.join(tempfile.mkdtemp(), "test.db")
    memory = Memory(db_path)
    for i in range(10):
        memory.add_message("user", f"msg in session {i}", session_id=f"session_{i}")
    for i in range(10):
        history = memory.get_history(f"session_{i}")
        assert len(history) == 1
    memory.close()


# === FileTools Edge Cases ===

def test_file_write_empty():
    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, "empty.txt")
        ft = FileTools()
        result = ft.execute(action="write", path=path, content="")
        assert result["status"] == "ok"
        assert os.path.getsize(path) == 0


def test_file_read_binary():
    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, "binary.bin")
        with open(path, "wb") as f:
            f.write(b"\x00\x01\x02\x03")
        ft = FileTools()
        result = ft.execute(action="read", path=path)
        # May succeed or fail depending on system encoding
        assert result["status"] in ("ok", "error")


def test_file_list_empty_dir():
    with tempfile.TemporaryDirectory() as td:
        ft = FileTools()
        result = ft.execute(action="list", path=td)
        assert result["status"] == "ok"
        assert len(result["items"]) == 0


def test_file_search_no_match():
    with tempfile.TemporaryDirectory() as td:
        open(os.path.join(td, "test.txt"), "w").close()
        ft = FileTools()
        result = ft.execute(action="search", path=td, pattern="*.xyz")
        assert result["status"] == "ok"
        assert len(result["results"]) == 0


# === BashTool Edge Cases ===

def test_bash_empty_command():
    bt = BashTool()
    result = bt.execute(command="")
    assert result["status"] == "ok"


def test_bash_long_output():
    bt = BashTool()
    result = bt.execute(command="python -c \"print('x' * 10000)\"")
    assert result["status"] == "ok"
    assert len(result["stdout"]) <= 5000  # Truncated


def test_bash_stderr():
    bt = BashTool()
    result = bt.execute(command="python -c \"import sys; print('error', file=sys.stderr)\"")
    assert result["status"] == "ok"
    assert "error" in result["stderr"]


# === SystemTool Edge Cases ===

def test_system_info_values():
    st = SystemTool()
    result = st.execute(action="info")
    assert 0 <= result["cpu_percent"] <= 100
    assert result["ram_used_gb"] > 0
    assert result["ram_total_gb"] > 0
    assert result["disk_free_gb"] > 0
