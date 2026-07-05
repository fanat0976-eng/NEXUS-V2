"""NEXUS V2 Agent — Qwen2.5 with function calling."""
import json
import re
import time
from nexus.core.llm import LLM
from nexus.core.memory import Memory
from nexus.core.config import Config


class Agent:
    def __init__(self, config: Config = None):
        self.config = config or Config()
        self.llm = None
        self._started = False
        self.memory = Memory()
        self._tools = {}
        self._skills = {}
        self._callbacks = {"on_think": None, "on_response": None, "on_tool": None}

    def start(self):
        if self._started:
            return
        self.llm = LLM(
            n_ctx=self.config.get("llm.n_ctx", 4096),
            n_threads=self.config.get("llm.n_threads", 8),
        )
        self._started = True

    def on(self, event: str, callback):
        self._callbacks[event] = callback

    def register_tool(self, name: str, tool):
        self._tools[name] = tool

    def register_skill(self, name: str, skill):
        self._skills[name] = skill

    def _build_tool_definitions(self) -> list[dict]:
        """Build OpenAI-format tool definitions from registered tools."""
        tool_defs = []

        # File tools
        tool_defs.append({
            "type": "function",
            "function": {
                "name": "file_read",
                "description": "Read file contents",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "File path to read"}
                    },
                    "required": ["path"]
                }
            }
        })
        tool_defs.append({
            "type": "function",
            "function": {
                "name": "file_write",
                "description": "Write content to file (creates directories if needed)",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "File path to write"},
                        "content": {"type": "string", "description": "Content to write"}
                    },
                    "required": ["path", "content"]
                }
            }
        })
        tool_defs.append({
            "type": "function",
            "function": {
                "name": "file_list",
                "description": "List files and directories",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Directory path (default: current)"}
                    }
                }
            }
        })
        tool_defs.append({
            "type": "function",
            "function": {
                "name": "file_search",
                "description": "Search for files by pattern",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "Directory to search in"},
                        "pattern": {"type": "string", "description": "Glob pattern (e.g. *.py)"}
                    },
                    "required": ["path", "pattern"]
                }
            }
        })

        # Bash tool
        tool_defs.append({
            "type": "function",
            "function": {
                "name": "bash",
                "description": "Execute shell command",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "command": {"type": "string", "description": "Command to execute"}
                    },
                    "required": ["command"]
                }
            }
        })

        # System tools
        tool_defs.append({
            "type": "function",
            "function": {
                "name": "system_info",
                "description": "Get system information (CPU, RAM, disk)",
                "parameters": {"type": "object", "properties": {}}
            }
        })
        tool_defs.append({
            "type": "function",
            "function": {
                "name": "system_processes",
                "description": "List top processes by CPU usage",
                "parameters": {"type": "object", "properties": {}}
            }
        })

        # Browser tools
        tool_defs.append({
            "type": "function",
            "function": {
                "name": "browser_open",
                "description": "Open URL in default browser",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url": {"type": "string", "description": "URL to open"}
                    },
                    "required": ["url"]
                }
            }
        })
        tool_defs.append({
            "type": "function",
            "function": {
                "name": "browser_search",
                "description": "Search the web and return results",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Search query"}
                    },
                    "required": ["query"]
                }
            }
        })

        # Clipboard tools
        tool_defs.append({
            "type": "function",
            "function": {
                "name": "clipboard_copy",
                "description": "Copy text to clipboard",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string", "description": "Text to copy"}
                    },
                    "required": ["text"]
                }
            }
        })
        tool_defs.append({
            "type": "function",
            "function": {
                "name": "clipboard_paste",
                "description": "Get text from clipboard",
                "parameters": {"type": "object", "properties": {}}
            }
        })

        # Screenshot tool
        tool_defs.append({
            "type": "function",
            "function": {
                "name": "screenshot",
                "description": "Take a screenshot and save to file",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {"type": "string", "description": "File path to save (optional)"}
                    }
                }
            }
        })

        # Network tools
        tool_defs.append({
            "type": "function",
            "function": {
                "name": "network_ip",
                "description": "Get local IP address and hostname",
                "parameters": {"type": "object", "properties": {}}
            }
        })
        tool_defs.append({
            "type": "function",
            "function": {
                "name": "network_ping",
                "description": "Ping a host",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "host": {"type": "string", "description": "Host to ping"}
                    },
                    "required": ["host"]
                }
            }
        })

        # DateTime tool
        tool_defs.append({
            "type": "function",
            "function": {
                "name": "datetime_now",
                "description": "Get current date and time",
                "parameters": {"type": "object", "properties": {}}
            }
        })

        # FocuZ timer tool
        tool_defs.append({
            "type": "function",
            "function": {
                "name": "focuz_timer",
                "description": "Pomodoro timer: start, pause, resume, stop, status. Use for focus/productivity.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string", "enum": ["start", "pause", "resume", "stop", "status"], "description": "Timer action"}
                    },
                    "required": ["action"]
                }
            }
        })

        # Daemon monitoring tool
        tool_defs.append({
            "type": "function",
            "function": {
                "name": "daemon_monitor",
                "description": "System monitoring: start/stop monitor, get stats, get alerts, list processes",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string", "enum": ["start", "stop", "stats", "alerts", "processes"], "description": "Monitor action"}
                    },
                    "required": ["action"]
                }
            }
        })

        return tool_defs

    def _execute_tool_call(self, tool_call: dict) -> str:
        """Execute a tool call from LLM response."""
        name = tool_call.get("name", "")
        args = tool_call.get("arguments", {})

        try:
            if name == "file_read":
                result = self._tools["file"].execute(action="read", path=args.get("path", ""))
            elif name == "file_write":
                result = self._tools["file"].execute(action="write", path=args.get("path", ""), content=args.get("content", ""))
            elif name == "file_list":
                result = self._tools["file"].execute(action="list", path=args.get("path", "."))
            elif name == "file_search":
                result = self._tools["file"].execute(action="search", path=args.get("path", "."), pattern=args.get("pattern", "*"))
            elif name == "bash":
                result = self._tools["bash"].execute(command=args.get("command", ""))
            elif name == "system_info":
                result = self._tools["system"].execute(action="info")
            elif name == "system_processes":
                result = self._tools["system"].execute(action="processes")
            elif name == "browser_open":
                result = self._tools["browser"].execute(action="open", url=args.get("url", ""))
            elif name == "browser_search":
                query = args.get("query", "")
                result = self._tools["browser"].execute(action="open", url=f"https://www.google.com/search?q={query}")
            elif name == "clipboard_copy":
                result = self._tools["clipboard"].execute(action="copy", text=args.get("text", ""))
            elif name == "clipboard_paste":
                result = self._tools["clipboard"].execute(action="paste")
            elif name == "screenshot":
                result = self._tools["screenshot"].execute(path=args.get("path", ""))
            elif name == "network_ip":
                result = self._tools["network"].execute(action="ip")
            elif name == "network_ping":
                result = self._tools["network"].execute(action="ping", host=args.get("host", "8.8.8.8"))
            elif name == "datetime_now":
                result = self._tools["datetime"].execute(action="now")
            elif name == "focuz_timer":
                result = self._tools["focuz"].execute(action=args.get("action", "status"))
            elif name == "daemon_monitor":
                result = self._tools["daemon"].execute(action=args.get("action", "stats"))
            else:
                return f"Unknown tool: {name}"

            # Format result
            if result.get("status") == "ok":
                if "content" in result:
                    return result["content"][:500]
                if "items" in result:
                    items = result["items"]
                    lines = [f"  {'D' if i.get('is_dir') else 'F'} {i['name']}" for i in items[:15]]
                    return f"Found {len(items)} items:\n" + "\n".join(lines)
                if "stdout" in result:
                    return result["stdout"][:500] or "(empty output)"
                if "processes" in result:
                    lines = [f"  {p['name']}: CPU {p.get('cpu_percent', 0)}%" for p in result["processes"][:10]]
                    return "Processes:\n" + "\n".join(lines)
                return result.get("message", "Done")
            return f"Error: {result.get('error', 'Unknown')}"

        except Exception as e:
            return f"Tool error: {e}"

    def chat(self, message: str, session_id: str = "default") -> str:
        """Process user message with function calling."""
        self.memory.add_message("user", message, session_id)

        # Build context
        history = self.memory.get_history(session_id, limit=20)
        messages = [{"role": h["role"], "content": h["content"]} for h in history]
        messages = self._fix_role_alternation(messages)

        # System prompt
        system = """You are NEXUS — an AI assistant with access to tools.

You MUST use tools when the user asks you to:
- Read/write/list/search files → use file_read, file_write, file_list, file_search
- Run commands → use bash
- Get system info → use system_info or system_processes
- Open websites → use browser_open
- Search the web → use browser_search

Always use the appropriate tool. Do NOT just describe what to do — actually do it using the tools.

When you need to use a tool, respond with a JSON block like:
```json
{"tool": "tool_name", "args": {"param": "value"}}
```

After receiving tool results, provide a summary to the user."""
        messages.insert(0, {"role": "system", "content": system})

        # Build tool definitions
        tool_defs = self._build_tool_definitions()

        if self._callbacks.get("on_think"):
            self._callbacks["on_think"]()

        # Call LLM with tools
        response = self.llm.chat(
            messages,
            max_tokens=self.config.get("llm.max_tokens", 1024),
            temperature=self.config.get("llm.temperature", 0.7),
            tools=tool_defs,
        )

        # Check for tool calls in response
        content = response.get("content", "")
        tool_calls = response.get("tool_calls", [])

        # Parse tool calls from text if not in structured format
        if not tool_calls and content:
            # Try ```json format first (most common)
            json_match = re.search(r'```json\s*(.*?)\s*```', content, re.DOTALL)
            if json_match:
                try:
                    parsed = json.loads(json_match.group(1))
                    if "tool" in parsed:
                        tool_calls.append({"name": parsed["tool"], "arguments": parsed.get("args", {})})
                except json.JSONDecodeError:
                    pass

            # Try <tool_call> format
            if not tool_calls:
                tool_call_matches = re.findall(r'<tool_call>\s*(.*?)\s*</tool_call>', content, re.DOTALL)
                for tc_str in tool_call_matches:
                    try:
                        parsed = json.loads(tc_str)
                        if "tool" in parsed:
                            tool_calls.append({"name": parsed["tool"], "arguments": parsed.get("args", {})})
                    except json.JSONDecodeError:
                        tool_match = re.search(r'"tool"\s*:\s*"([^"]+)"', tc_str)
                        if tool_match:
                            tool_calls.append({"name": tool_match.group(1), "arguments": {}})

        # Execute tool calls
        if tool_calls:
            print(f"[DEBUG] Found {len(tool_calls)} tool calls: {tool_calls}")
            tool_results = []
            for tc in tool_calls:
                if self._callbacks.get("on_tool"):
                    self._callbacks["on_tool"](tc["name"], tc.get("arguments", {}))
                result = self._execute_tool_call(tc)
                tool_results.append(f"[{tc['name']}] {result}")

            # Feed results back to LLM for summary
            messages.append({"role": "assistant", "content": content})
            messages.append({"role": "user", "content": "Tool results:\n" + "\n".join(tool_results) + "\n\nSummarize these results for the user."})

            summary_response = self.llm.chat(
                messages,
                max_tokens=512,
                temperature=0.7,
            )
            final_response = summary_response.get("content", content)
        else:
            final_response = content

        self.memory.add_message("assistant", final_response, session_id)

        if self._callbacks.get("on_response"):
            self._callbacks["on_response"](final_response)

        return final_response

    def run_skill(self, skill_name: str, **kwargs) -> dict:
        if skill_name not in self._skills:
            return {"error": f"Skill not found: {skill_name}"}
        return self._skills[skill_name].execute(**kwargs)

    def run_tool(self, tool_name: str, **kwargs) -> dict:
        if tool_name not in self._tools:
            return {"error": f"Tool not found: {tool_name}"}
        return self._tools[tool_name].execute(**kwargs)

    def close(self):
        if self.llm:
            self.llm.close()
        self.memory.close()

    @staticmethod
    def _fix_role_alternation(messages: list[dict]) -> list[dict]:
        if not messages:
            return messages
        fixed = [messages[0]]
        for msg in messages[1:]:
            if msg["role"] == fixed[-1]["role"]:
                fixed[-1]["content"] += "\n" + msg["content"]
            else:
                fixed.append(msg)
        if fixed and fixed[-1]["role"] != "user":
            fixed.append({"role": "user", "content": "Continue."})
        return fixed
