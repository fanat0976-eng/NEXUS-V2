"""Tests for NEXUS core — Agent, LLM, Memory, Config."""
import asyncio
import pytest
import tempfile
import os
from unittest.mock import AsyncMock, MagicMock, patch
from nexus.core.agent import Agent
from nexus.core.config import Config
from nexus.core.memory import Memory


# === Config Tests ===

def test_config_default():
    config = Config()
    assert config.get("nexus.name") == "NEXUS"
    assert config.get("llm.n_ctx") == 2048


def test_config_set_get():
    config = Config()
    config.set("test.key", "value")
    assert config.get("test.key") == "value"


def test_config_missing():
    config = Config()
    assert config.get("nonexistent.key", "default") == "default"


# === Memory Tests ===

def test_memory_init():
    with tempfile.TemporaryDirectory() as td:
        db = Memory(os.path.join(td, "test.db"))
        db.close()


def test_memory_add_get():
    db_path = os.path.join(tempfile.mkdtemp(), "test.db")
    db = Memory(db_path)
    db.add_message("user", "hello")
    db.add_message("assistant", "hi there")
    history = db.get_history()
    assert len(history) == 2
    roles = [h["role"] for h in history]
    assert "user" in roles
    assert "assistant" in roles
    db.close()


def test_memory_session():
    with tempfile.TemporaryDirectory() as td:
        db = Memory(os.path.join(td, "test.db"))
        db.add_message("user", "msg1", session_id="s1")
        db.add_message("user", "msg2", session_id="s2")
        assert len(db.get_history("s1")) == 1
        assert len(db.get_history("s2")) == 1
        db.close()


def test_memory_notes():
    with tempfile.TemporaryDirectory() as td:
        db = Memory(os.path.join(td, "test.db"))
        db.save_note("key1", "value1")
        assert db.get_note("key1") == "value1"
        assert db.get_note("missing") is None
        db.close()


def test_memory_clear():
    with tempfile.TemporaryDirectory() as td:
        db = Memory(os.path.join(td, "test.db"))
        db.add_message("user", "hello", session_id="s1")
        db.clear_session("s1")
        assert len(db.get_history("s1")) == 0
        db.close()


def test_memory_thread_safety():
    """Memory should work from multiple threads."""
    import threading
    with tempfile.TemporaryDirectory() as td:
        db = Memory(os.path.join(td, "test.db"))
        errors = []

        def writer():
            for i in range(10):
                try:
                    db.add_message("user", f"msg{i}")
                except Exception as e:
                    errors.append(str(e))

        threads = [threading.Thread(target=writer) for _ in range(3)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0
        assert len(db.get_history()) == 30
        db.close()


# === Agent Tests ===

def test_agent_init():
    with tempfile.TemporaryDirectory() as td:
        config = Config(os.path.join(td, "config.json"))
        agent = Agent(config)
        assert agent.llm is None
        agent.close()


def test_agent_register_tool():
    config = Config()
    agent = Agent(config)
    mock_tool = MagicMock()
    mock_tool.description = "test tool"
    agent.register_tool("test", mock_tool)
    assert "test" in agent._tools
    agent.close()


def test_agent_run_tool():
    config = Config()
    agent = Agent(config)
    mock_tool = MagicMock()
    mock_tool.execute.return_value = {"status": "ok"}
    agent.register_tool("test", mock_tool)
    result = agent.run_tool("test", param="value")
    assert result["status"] == "ok"
    mock_tool.execute.assert_called_once_with(param="value")
    agent.close()


def test_agent_run_tool_missing():
    config = Config()
    agent = Agent(config)
    result = agent.run_tool("nonexistent")
    assert "error" in result
    agent.close()


def test_agent_chat_without_llm():
    """Chat without LLM should raise error."""
    config = Config()
    agent = Agent(config)
    with pytest.raises(Exception):
        agent.chat("hello")
    agent.close()


# === LLM Tests ===

def test_llm_find_model():
    from nexus.core.llm import find_model
    model = find_model()
    assert model is not None
    assert "gemma" in model.lower()


def test_llm_init():
    from nexus.core.llm import LLM
    llm = LLM()
    assert "gemma" in llm.model_name.lower()
    llm.close()


def test_llm_chat():
    from nexus.core.llm import LLM
    llm = LLM()
    response = llm.chat([{"role": "user", "content": "Say OK"}])
    assert isinstance(response, str)
    assert len(response) > 0
    llm.close()


def test_llm_chat_system_role():
    """Gemma doesn't support system role — should merge into user."""
    from nexus.core.llm import LLM
    llm = LLM()
    response = llm.chat([
        {"role": "system", "content": "You are helpful"},
        {"role": "user", "content": "Say hello"},
    ])
    assert isinstance(response, str)
    llm.close()
