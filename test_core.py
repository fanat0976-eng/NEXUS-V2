"""Test NEXUS core."""
from nexus.core.agent import Agent
from nexus.core.config import Config
from nexus.tools.file_tools import FileTools
from nexus.tools.bash_tool import BashTool
from nexus.tools.system_tool import SystemTool

config = Config()
agent = Agent(config)
agent.register_tool("file", FileTools())
agent.register_tool("bash", BashTool())
agent.register_tool("system", SystemTool())

print("Starting LLM...")
agent.start()
print(f"Model: {agent.llm.model_name}")

print("\nTest 1: Chat")
r = agent.chat("Say hello in one word")
print(f"Response: {r}")

print("\nTest 2: System info")
r = agent.run_tool("system", action="info")
print(f"CPU: {r['cpu_percent']}%, RAM: {r['ram_percent']}%")

print("\nTest 3: History")
h = agent.memory.get_history()
print(f"Messages: {len(h)}")

agent.close()
print("\nAll tests passed!")
