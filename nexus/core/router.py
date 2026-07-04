"""Tool router — detects when to use tools based on keywords."""
import re


class ToolRouter:
    """Routes user messages to appropriate tools based on patterns."""

    def __init__(self, tools: dict):
        self.tools = tools
        self._patterns = {
            "file": [
                r"(прочитай|открой|покажи|read|open|show)\s+(файл|file|файлик)\s+(\S+)",
                r"(создай|напиши|запиши|create|write|save)\s+(файл|file)\s+(\S+)",
                r"(покажи|show)\s+(файлы|files|папк[уи]|folder|directory)",
                r"(найди|search|find)\s+(файлы?|files?)\s+(\S+)",
                r"(создай|make|mkdir)\s+(папку|folder|directory)\s+(\S+)",
                r"(удали|delete|remove)\s+(файл|file)\s+(\S+)",
            ],
            "system": [
                r"(инфо|info)\s+(систем|system| computer|pc)",
                r"(состояние|status|система)\s*(компьютера|computer|pc)?",
                r"(топ|top)\s+(процесс|process|задач|task)",
                r"(процессы|processes|задачи|tasks)\s*(топ|top)?",
                r"(cpu|ram|память|memory|диск|disk)\s*(статус|status)?",
            ],
            "bash": [
                r"(выполни|запусти|run|execute)\s+(команду|command)?\s*(.+)",
                r"(пинг|ping)\s+(\S+)",
            ],
            "browser": [
                r"(открой|open)\s+(сайт|site|страницу|page|url)\s+(\S+)",
                r"(открой|open)\s+(https?://\S+)",
                r"(загрузи|fetch|скачай|download)\s+(страницу|page|контент|content)\s+(\S+)",
                r"(найди|search|find)\s+(в интернет|in internet|в сети|online|веб|web|google)\s+(.+)",
                r"(поиск|search|найди)\s+(.+)",
            ],
            "smart_home": [
                r"(включи|turn on|включить)\s+(свет|light|лампу|lamp|switch)",
                r"(выключи|turn off|выключить)\s+(свет|light|лампу|lamp|switch)",
                r"(покажи|show)\s+(датчики|sensors?|камеры?|cameras?)",
            ],
        }

    def route(self, message: str) -> tuple[str, dict] | None:
        """Try to route message to a tool. Returns (tool_name, params) or None."""
        msg_lower = message.lower()

        for tool_name, patterns in self._patterns.items():
            if tool_name not in self.tools:
                continue
            for pattern in patterns:
                match = re.search(pattern, msg_lower)
                if match:
                    return self._extract_params(tool_name, match, message)
        return None

    def _extract_params(self, tool_name: str, match: re.Match, message: str) -> tuple[str, dict]:
        """Extract parameters from regex match."""
        groups = match.groups()

        if tool_name == "file":
            if any(w in message.lower() for w in ["прочитай", "открой", "покажи", "read", "open", "show"]):
                path = groups[-1] if groups else ""
                return "file", {"action": "read", "path": self._expand_path(path)}
            elif any(w in message.lower() for w in ["создай", "напиши", "запиши", "create", "write"]):
                path = groups[-1] if groups else ""
                return "file", {"action": "write", "path": self._expand_path(path), "content": ""}
            elif any(w in message.lower() for w in ["список", "list", "папк", "folder", "directory"]):
                path = groups[-1] if groups else ""
                return "file", {"action": "list", "path": self._expand_path(path) or "."}
            elif any(w in message.lower() for w in ["найди", "search", "find"]):
                path = groups[-1] if groups else "."
                return "file", {"action": "search", "path": self._expand_path(path), "pattern": "*"}
            elif any(w in message.lower() for w in ["создай", "make", "mkdir"]):
                path = groups[-1] if groups else ""
                return "file", {"action": "write", "path": self._expand_path(path) + "/.gitkeep", "content": ""}

        elif tool_name == "bash":
            cmd = groups[-1] if groups else message
            # Extract the actual command
            cmd_match = re.search(r"(?:выполни|запусти|run|execute)\s+(?:команду|command)?\s*(.+)", message.lower())
            if cmd_match:
                cmd = cmd_match.group(1)
            return "bash", {"command": cmd}

        elif tool_name == "system":
            if any(w in message.lower() for w in ["процессы", "processes", "задачи", "tasks", "топ"]):
                return "system", {"action": "processes"}
            return "system", {"action": "info"}

        elif tool_name == "browser":
            url = groups[-1] if groups else ""
            # Check if URL is in the message
            url_match = re.search(r"(https?://\S+)", message)
            if url_match:
                url = url_match.group(1)
            if any(w in message.lower() for w in ["загрузи", "fetch", "скачай", "download"]):
                return "browser", {"action": "fetch", "url": url}
            return "browser", {"action": "open", "url": url}

        elif tool_name == "smart_home":
            if any(w in message.lower() for w in ["включи", "turn on", "включить"]):
                device = groups[-1] if groups else "light"
                return "smart_home", {"action": "turn_on", "device": device}
            elif any(w in message.lower() for w in ["выключи", "turn off", "выключить"]):
                device = groups[-1] if groups else "light"
                return "smart_home", {"action": "turn_off", "device": device}
            return "smart_home", {"action": "status", "device": "all"}

        return tool_name, {}

    def _expand_path(self, path: str) -> str:
        """Expand ~ and common paths."""
        if not path:
            return ""
        path = path.strip()
        if path.startswith("~"):
            return str(Path.home() / path[2:])
        return path


from pathlib import Path
