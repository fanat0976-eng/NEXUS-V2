"""NEXUS Agent — main orchestrator."""
import time
from nexus.core.llm import LLM
from nexus.core.memory import Memory
from nexus.core.config import Config
from nexus.core.router import ToolRouter


class Agent:
    def __init__(self, config: Config = None):
        self.config = config or Config()
        self.llm = None
        self._started = False
        self.memory = Memory()
        self._tools = {}
        self._skills = {}
        self._callbacks = {"on_think": None, "on_response": None, "on_tool": None}
        self._router = None

    def start(self):
        """Initialize LLM (safe to call multiple times)."""
        if self._started:
            return
        self.llm = LLM(
            n_ctx=self.config.get("llm.n_ctx", 2048),
            n_threads=self.config.get("llm.n_threads", 8),
        )
        self._started = True

    def on(self, event: str, callback):
        """Register event callback."""
        self._callbacks[event] = callback

    def register_tool(self, name: str, tool):
        """Register a tool."""
        self._tools[name] = tool
        self._router = ToolRouter(self._tools)  # Rebuild router

    def register_skill(self, name: str, skill):
        """Register a skill."""
        self._skills[name] = skill

    def chat(self, message: str, session_id: str = "default") -> str:
        """Process user message and return response."""
        self.memory.add_message("user", message, session_id)

        # Try tool routing first (for small models that can't do function calling)
        if self._router:
            route = self._router.route(message)
            if route:
                tool_name, params = route
                if self._callbacks.get("on_tool"):
                    self._callbacks["on_tool"](tool_name, params)

                # Handle file write with content from user message
                if tool_name == "file" and params.get("action") == "write" and not params.get("content"):
                    # Try to extract content from the message
                    content_match = message.split("содержимое")[-1].strip() if "содержимое" in message else ""
                    if content_match:
                        params["content"] = content_match
                    else:
                        params["content"] = f"Created by NEXUS for: {message[:50]}"

                result = self.run_tool(tool_name, **params)

                # Format response
                if result.get("status") == "ok":
                    if "content" in result:
                        response = f"[{tool_name}] {result['content'][:200]}"
                    elif "items" in result:
                        items = result["items"]
                        response = f"[{tool_name}] Найдено {len(items)} элементов:\n"
                        for item in items[:10]:
                            prefix = "📁" if item.get("is_dir") else "📄"
                            response += f"  {prefix} {item['name']}\n"
                    elif "stdout" in result:
                        response = f"[{tool_name}] {result['stdout'][:200]}"
                    elif "processes" in result:
                        procs = result["processes"]
                        response = f"[{tool_name}] Топ процессов:\n"
                        for p in procs[:5]:
                            response += f"  {p['name']}: CPU {p.get('cpu_percent', 0)}%\n"
                    else:
                        response = f"[{tool_name}] {result.get('message', 'Выполнено')}"
                else:
                    response = f"[{tool_name}] Ошибка: {result.get('error', 'Unknown')}"

                self.memory.add_message("assistant", response, session_id)
                if self._callbacks.get("on_response"):
                    self._callbacks["on_response"](response)
                return response

        # Fall back to LLM
        history = self.memory.get_history(session_id, limit=20)
        messages = [{"role": h["role"], "content": h["content"]} for h in history]
        messages = self._fix_role_alternation(messages)

        tools_desc = "\n".join([f"- {name}: {getattr(t, 'description', '')}" for name, t in self._tools.items()])
        system = f"""You are NEXUS — an AI assistant.
You help with files, code, system tasks, and smart home.
Tools available: {tools_desc if tools_desc else 'none'}
Be concise and helpful."""

        messages.insert(0, {"role": "system", "content": system})

        if self._callbacks.get("on_think"):
            self._callbacks["on_think"]()

        response = self.llm.chat(
            messages,
            max_tokens=self.config.get("llm.max_tokens", 512),
            temperature=self.config.get("llm.temperature", 0.7),
        )

        self.memory.add_message("assistant", response, session_id)

        if self._callbacks.get("on_response"):
            self._callbacks["on_response"](response)

        return response

    def run_skill(self, skill_name: str, **kwargs) -> dict:
        """Execute a skill."""
        if skill_name not in self._skills:
            return {"error": f"Skill not found: {skill_name}"}
        return self._skills[skill_name].execute(**kwargs)

    def run_tool(self, tool_name: str, **kwargs) -> dict:
        """Execute a tool."""
        if tool_name not in self._tools:
            return {"error": f"Tool not found: {tool_name}"}
        return self._tools[tool_name].execute(**kwargs)

    def close(self):
        """Cleanup."""
        if self.llm:
            self.llm.close()
        self.memory.close()

    @staticmethod
    def _fix_role_alternation(messages: list[dict]) -> list[dict]:
        """Ensure messages alternate user/assistant (Gemma requirement)."""
        if not messages:
            return messages
        fixed = [messages[0]]
        for msg in messages[1:]:
            if msg["role"] == fixed[-1]["role"]:
                # Merge same-role messages
                fixed[-1]["content"] += "\n" + msg["content"]
            else:
                fixed.append(msg)
        # Ensure ends with user message (for LLM to respond)
        if fixed and fixed[-1]["role"] != "user":
            fixed.append({"role": "user", "content": "Continue."})
        return fixed
