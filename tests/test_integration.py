"""Integration tests — full workflow testing."""
import pytest
import tempfile
import os
from nexus.core.agent import Agent
from nexus.core.config import Config
from nexus.core.memory import Memory
from nexus.tools.file_tools import FileTools
from nexus.tools.bash_tool import BashTool
from nexus.tools.system_tool import SystemTool
from nexus.skills.brainstorm import BrainstormSkill
from nexus.skills.plan import PlanSkill
from nexus.skills.tdd import TDDSkill
from nexus.skills.review import ReviewSkill
from nexus.skills.debug import DebugSkill


# === Agent + Tools Integration ===

def test_agent_with_all_tools():
    config = Config()
    agent = Agent(config)
    agent.register_tool("file", FileTools())
    agent.register_tool("bash", BashTool())
    agent.register_tool("system", SystemTool())
    assert len(agent._tools) == 3
    agent.close()


def test_agent_run_all_tools():
    config = Config()
    agent = Agent(config)
    agent.register_tool("file", FileTools())
    agent.register_tool("bash", BashTool())
    agent.register_tool("system", SystemTool())

    # Test each tool
    r = agent.run_tool("system", action="info")
    assert r["status"] == "ok"

    r = agent.run_tool("bash", command="echo test")
    assert r["status"] == "ok"

    r = agent.run_tool("file", action="list", path=".")
    assert r["status"] == "ok"

    agent.close()


# === Agent + Skills Integration ===

def test_agent_with_all_skills():
    config = Config()
    agent = Agent(config)
    agent.register_skill("brainstorm", BrainstormSkill())
    agent.register_skill("plan", PlanSkill())
    agent.register_skill("tdd", TDDSkill())
    agent.register_skill("review", ReviewSkill())
    agent.register_skill("debug", DebugSkill())
    assert len(agent._skills) == 5
    agent.close()


def test_agent_run_all_skills():
    config = Config()
    agent = Agent(config)
    agent.register_skill("brainstorm", BrainstormSkill())
    agent.register_skill("plan", PlanSkill())
    agent.register_skill("tdd", TDDSkill())
    agent.register_skill("review", ReviewSkill())
    agent.register_skill("debug", DebugSkill())

    r = agent.run_skill("brainstorm", task="test")
    assert r["status"] == "ok"

    r = agent.run_skill("plan", task="test")
    assert r["status"] == "ok"

    r = agent.run_skill("tdd", task="test")
    assert r["status"] == "ok"

    r = agent.run_skill("review", code="x = 1")
    assert r["status"] == "ok"

    r = agent.run_skill("debug", error="test error")
    assert r["status"] == "ok"

    agent.close()


# === Memory + Agent Integration ===

def test_memory_persists_across_sessions():
    """Memory should persist data between Agent instances."""
    db_path = os.path.join(tempfile.mkdtemp(), "test.db")

    # First session
    agent1 = Agent(Config())
    agent1.memory = Memory(db_path)
    agent1.memory.add_message("user", "hello from session 1")
    agent1.close()

    # Second session
    agent2 = Agent(Config())
    agent2.memory = Memory(db_path)
    history = agent2.memory.get_history()
    assert len(history) == 1
    assert history[0]["content"] == "hello from session 1"
    agent2.close()


# === File Tools + Memory Integration ===

def test_file_and_memory():
    """File tools should work with memory tracking."""
    db_path = os.path.join(tempfile.mkdtemp(), "test.db")
    config = Config()
    agent = Agent(config)
    agent.memory = Memory(db_path)
    agent.register_tool("file", FileTools())

    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, "test.txt")
        agent.run_tool("file", action="write", path=path, content="hello")
        result = agent.run_tool("file", action="read", path=path)
        assert result["content"] == "hello"

        agent.memory.add_message("user", f"Created file at {path}")
        history = agent.memory.get_history()
        assert len(history) == 1

    agent.close()


# === Skills + Agent Integration ===

def test_skill_chain():
    """Skills should work together in a chain."""
    config = Config()
    agent = Agent(config)
    agent.register_skill("brainstorm", BrainstormSkill())
    agent.register_skill("plan", PlanSkill())

    # Brainstorm first
    bs = agent.run_skill("brainstorm", task="Build a REST API")
    assert bs["status"] == "ok"

    # Then plan
    plan = agent.run_skill("plan", task="Build a REST API")
    assert plan["status"] == "ok"
    assert plan["total_steps"] >= 3

    agent.close()


# === Config + Agent Integration ===

def test_config_persists():
    """Config should persist settings."""
    config_path = os.path.join(tempfile.mkdtemp(), "config.json")
    config = Config(config_path)
    config.set("test.key", "value")
    config.save()

    # Load from file
    config2 = Config(config_path)
    assert config2.get("test.key") == "value"


# === Edge Cases ===

def test_empty_message():
    config = Config()
    agent = Agent(config)
    r = agent.run_tool("file", action="read", path="")
    # Empty path should either error or return something
    assert "status" in r or "error" in r or "content" in r
    agent.close()


def test_concurrent_tool_calls():
    """Multiple tools should work without conflicts."""
    import threading
    config = Config()
    agent = Agent(config)
    agent.register_tool("system", SystemTool())

    results = []
    errors = []

    def call_tool():
        try:
            r = agent.run_tool("system", action="info")
            results.append(r)
        except Exception as e:
            errors.append(str(e))

    threads = [threading.Thread(target=call_tool) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert len(errors) == 0
    assert len(results) == 5
    agent.close()


def test_rapid_messages():
    """Rapid message sending should not crash."""
    db_path = os.path.join(tempfile.mkdtemp(), "test.db")
    memory = Memory(db_path)

    for i in range(50):
        memory.add_message("user", f"message {i}")

    history = memory.get_history(limit=10)
    assert len(history) == 10
    memory.close()
