"""Terminal HUD — full-featured terminal interface."""
import threading
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QTextEdit, QLineEdit, QLabel
)
from PyQt6.QtCore import Qt, pyqtSignal, QObject
from PyQt6.QtGui import QFont, QTextCursor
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
        self.setMinimumSize(600, 400)
        self.resize(700, 500)
        self.setStyleSheet(STYLESHEET)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)

        # Status bar
        self.status = QLabel("NEXUS Terminal v0.1.0 — Type 'help' for commands")
        self.status.setStyleSheet(f"color: {COLORS['subtext']}; font-size: 11px;")
        layout.addWidget(self.status)

        # Output
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Consolas", 12))
        layout.addWidget(self.output)

        # Input
        self.input = QLineEdit()
        self.input.setFont(QFont("Consolas", 12))
        self.input.setPlaceholderText(">>> ")
        self.input.returnPressed.connect(self._send)
        layout.addWidget(self.input)

    def _send(self):
        text = self.input.text().strip()
        if not text:
            return

        self.output.append(f"<span style='color:{COLORS['blue']}'>You:</span> {text}")
        self.input.clear()

        # Handle built-in commands
        if text.lower() in ("help", "?"):
            self._show_help()
            return
        if text.lower() in ("clear", "cls"):
            self.output.clear()
            return
        if text.lower() in ("status", "info"):
            r = self.agent.run_tool("system", action="info")
            self.output.append(f"<span style='color:{COLORS['teal']}'>CPU:</span> {r.get('cpu_percent', '?')}%  "
                             f"<span style='color:{COLORS['teal']}'>RAM:</span> {r.get('ram_percent', '?')}%")
            return
        if text.lower() in ("history",):
            h = self.agent.memory.get_history(limit=10)
            for msg in h[-5:]:
                role = "You" if msg["role"] == "user" else "NEXUS"
                color = COLORS["blue"] if msg["role"] == "user" else COLORS["green"]
                self.output.append(f"<span style='color:{color}'>{role}:</span> {msg['content'][:100]}")
            return

        # AI response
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
        self.input.setFocus()
        self.status.setText("NEXUS Terminal v0.1.0")

    def _on_status(self, msg):
        self.status.setText(msg)

    def _show_help(self):
        help_text = """
<span style="color:{color}">NEXUS Commands:</span>
  help/?      — Show this help
  status/info — System information
  history     — Conversation history
  clear/cls   — Clear screen
  quit/exit   — Exit

<span style="color:{color}">Natural language:</span>
  Just type your question or task in any language.
  NEXUS can: chat, translate, analyze files, run commands.
""".format(color=COLORS["purple"])
        self.output.append(help_text)
