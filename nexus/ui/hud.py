"""Terminal HUD — terminal with tool selector."""
import threading
import json
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QLineEdit,
    QLabel, QComboBox, QPushButton, QGroupBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QObject
from PyQt6.QtGui import QFont
from nexus.ui.theme import STYLESHEET, COLORS


class WorkerSignals(QObject):
    response = pyqtSignal(str)
    status = pyqtSignal(str)


class TerminalHUD(QWidget):
    def __init__(self, agent):
        super().__init__()
        self.agent = agent
        self.signals = WorkerSignals()
        self.signals.response.connect(self._on_response)
        self.signals.status.connect(self._on_status)

        self.setWindowTitle("NEXUS Terminal")
        self.setMinimumSize(650, 450)
        self.resize(700, 500)
        self.setStyleSheet(STYLESHEET)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)

        # Status bar
        self.status = QLabel("NEXUS Terminal v0.1.0")
        self.status.setStyleSheet(f"color: {COLORS['subtext']}; font-size: 11px;")
        layout.addWidget(self.status)

        # Tool selector
        tool_group = QGroupBox("Tool")
        tool_layout = QHBoxLayout()

        self.tool_combo = QComboBox()
        self.tool_combo.addItems(["Chat (AI)", "File", "Bash", "System", "Browser", "Smart Home"])
        self.tool_combo.currentTextChanged.connect(self._on_tool_change)
        tool_layout.addWidget(self.tool_combo)

        self.tool_params = QLineEdit()
        self.tool_params.setPlaceholderText("Parameters...")
        self.tool_params.setFont(QFont("Consolas", 11))
        tool_layout.addWidget(self.tool_params)

        self.exec_btn = QPushButton("Run")
        self.exec_btn.clicked.connect(self._exec_tool)
        tool_layout.addWidget(self.exec_btn)

        tool_group.setLayout(tool_layout)
        layout.addWidget(tool_group)

        # Output
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Consolas", 11))
        layout.addWidget(self.output)

        # Chat input
        self.input = QLineEdit()
        self.input.setFont(QFont("Consolas", 11))
        self.input.setPlaceholderText("Chat message...")
        self.input.returnPressed.connect(self._send_chat)
        layout.addWidget(self.input)

    def _on_tool_change(self, tool_name):
        """Update placeholder when tool changes."""
        placeholders = {
            "Chat (AI)": "Type your message...",
            "File": "action path [content] — e.g., 'read test.txt'",
            "Bash": "command — e.g., 'dir' or 'echo hello'",
            "System": "info or processes",
            "Browser": "open URL or fetch URL",
            "Smart Home": "turn_on light or status",
        }
        self.tool_params.setPlaceholderText(placeholders.get(tool_name, ""))

    def _exec_tool(self):
        """Execute selected tool."""
        tool_name = self.tool_combo.currentText()
        params_text = self.tool_params.text().strip()

        if tool_name == "Chat (AI)":
            if params_text:
                self._run_chat(params_text)
            return

        # Parse tool params
        tool_map = {
            "File": "file",
            "Bash": "bash",
            "System": "system",
            "Browser": "browser",
            "Smart Home": "smart_home",
        }

        tool_key = tool_map.get(tool_name)
        if not tool_key:
            return

        self.output.append(f"<span style='color:{COLORS['purple']}'>[{tool_name}]</span> {params_text}")
        self.status.setText(f"Running {tool_name}...")
        self.exec_btn.setEnabled(False)

        def _run():
            try:
                result = self._parse_and_run(tool_key, params_text)
                self.signals.response.emit(result)
            except Exception as e:
                self.signals.response.emit(f"Error: {e}")

        threading.Thread(target=_run, daemon=True).start()

    def _parse_and_run(self, tool_key: str, params_text: str) -> str:
        """Parse params and run tool."""
        parts = params_text.split(maxsplit=1)
        action = parts[0] if parts else "info"
        arg = parts[1] if len(parts) > 1 else ""

        if tool_key == "file":
            if action in ("read", "write", "list", "search"):
                result = self.agent.run_tool("file", action=action, path=arg or ".")
            else:
                result = self.agent.run_tool("file", action="read", path=action)

        elif tool_key == "bash":
            result = self.agent.run_tool("bash", command=params_text)

        elif tool_key == "system":
            result = self.agent.run_tool("system", action=action)

        elif tool_key == "browser":
            if action == "fetch":
                result = self.agent.run_tool("browser", action="fetch", url=arg)
            else:
                result = self.agent.run_tool("browser", action="open", url=action)

        elif tool_key == "smart_home":
            result = self.agent.run_tool("smart_home", action=action, device=arg or "light")

        else:
            return f"Unknown tool: {tool_key}"

        return self._format_result(result)

    def _format_result(self, result: dict) -> str:
        """Format tool result for display."""
        if result.get("status") == "ok":
            if "content" in result:
                return result["content"][:500]
            if "items" in result:
                lines = [f"  {'📁' if i.get('is_dir') else '📄'} {i['name']}" for i in result["items"][:15]]
                return f"Found {len(result['items'])} items:\n" + "\n".join(lines)
            if "stdout" in result:
                return result["stdout"][:500] or "(empty)"
            if "processes" in result:
                lines = [f"  {p['name']}: CPU {p.get('cpu_percent', 0)}%, RAM {p.get('memory_percent', 0):.1f}%" for p in result["processes"][:10]]
                return "Top processes:\n" + "\n".join(lines)
            return result.get("message", "Done")
        return f"Error: {result.get('error', 'Unknown')}"

    def _send_chat(self):
        """Send chat message to AI."""
        text = self.input.text().strip()
        if not text:
            return
        self._run_chat(text)

    def _run_chat(self, text):
        self.output.append(f"<span style='color:{COLORS['blue']}'>You:</span> {text}")
        self.input.clear()
        self.status.setText("Thinking...")
        self.input.setEnabled(False)

        def _run():
            try:
                response = self.agent.chat(text)
                self.signals.response.emit(response)
            except Exception as e:
                self.signals.response.emit(f"Error: {e}")

        threading.Thread(target=_run, daemon=True).start()

    def _on_response(self, text):
        self.output.append(f"<span style='color:{COLORS['green']}'>NEXUS:</span> {text}")
        self.output.append("")
        self.input.setEnabled(True)
        self.exec_btn.setEnabled(True)
        self.input.setFocus()
        self.status.setText("NEXUS Terminal v0.1.0")

    def _on_status(self, msg):
        self.status.setText(msg)
