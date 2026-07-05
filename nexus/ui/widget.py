"""Floating widget — mini (chat) and hub (full terminal) modes."""
import threading
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QLineEdit, QPushButton, QLabel
)
from PyQt6.QtCore import Qt, pyqtSignal, QObject
from PyQt6.QtGui import QFont
from nexus.ui.theme import STYLESHEET, COLORS


class WorkerSignals(QObject):
    response = pyqtSignal(str)
    status = pyqtSignal(str)
    error = pyqtSignal(str)


class FloatingWidget(QWidget):
    def __init__(self, agent, mode="mini"):
        super().__init__()
        self.agent = agent
        self.mode = mode
        self.signals = WorkerSignals()
        self.signals.response.connect(self._on_response)
        self.signals.error.connect(self._on_error)
        self.signals.status.connect(self._on_status)

        self.setWindowTitle("NEXUS")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setStyleSheet(STYLESHEET)
        self._drag_pos = None

        if mode == "mini":
            self.setFixedSize(320, 200)
        else:
            self.setFixedSize(700, 500)

        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(4)

        # Header with mode label
        header = QHBoxLayout()
        mode_text = "MINI" if self.mode == "mini" else "HUB"
        self.status_label = QLabel(f"NEXUS [{mode_text}]")
        self.status_label.setStyleSheet(f"color: {COLORS['blue']}; font-weight: bold;")
        header.addWidget(self.status_label)
        header.addStretch()

        # Toggle button
        self.toggle_btn = QPushButton("Switch")
        self.toggle_btn.setFixedSize(60, 24)
        self.toggle_btn.setStyleSheet(f"font-size: 10px; padding: 2px;")
        self.toggle_btn.clicked.connect(self._toggle_mode)
        header.addWidget(self.toggle_btn)

        layout.addLayout(header)

        # Output
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Consolas", 11 if self.mode == "mini" else 12))
        if self.mode == "mini":
            self.output.setMaximumHeight(100)
        layout.addWidget(self.output)

        # Input
        row = QHBoxLayout()
        self.input = QLineEdit()
        self.input.setPlaceholderText("Ask NEXUS..." if self.mode == "mini" else ">>> ")
        self.input.setFont(QFont("Consolas", 11))
        self.input.returnPressed.connect(self._send)
        row.addWidget(self.input)

        self.send_btn = QPushButton(">")
        self.send_btn.setFixedSize(30, 30)
        self.send_btn.clicked.connect(self._send)
        row.addWidget(self.send_btn)
        layout.addLayout(row)

    def _toggle_mode(self):
        """Toggle between mini and hub mode."""
        if self.mode == "mini":
            self.mode = "hub"
            self.setFixedSize(700, 500)
            self.output.setFont(QFont("Consolas", 12))
            self.output.setMaximumHeight(9999)
            self.input.setPlaceholderText(">>> ")
            self.status_label.setText("NEXUS [HUB]")
        else:
            self.mode = "mini"
            self.setFixedSize(320, 200)
            self.output.setFont(QFont("Consolas", 11))
            self.output.setMaximumHeight(100)
            self.input.setPlaceholderText("Ask NEXUS...")
            self.status_label.setText("NEXUS [MINI]")

    def _send(self):
        text = self.input.text().strip()
        if not text:
            return
        self.output.append(f"<b style='color:{COLORS['blue']}'>You:</b> {text}")
        self.input.clear()
        self.send_btn.setEnabled(False)
        self.status_label.setText("Thinking...")

        def _run():
            try:
                response = self.agent.chat(text)
                self.signals.response.emit(response)
            except Exception as e:
                self.signals.error.emit(str(e))

        threading.Thread(target=_run, daemon=True).start()

    def _on_response(self, text):
        self.output.append(f"<b style='color:{COLORS['green']}'>NEXUS:</b> {text}")
        self.send_btn.setEnabled(True)
        mode_text = "MINI" if self.mode == "mini" else "HUB"
        self.status_label.setText(f"NEXUS [{mode_text}]")

    def _on_error(self, msg):
        self.output.append(f"<b style='color:{COLORS['red']}'>Error:</b> {msg}")
        self.send_btn.setEnabled(True)
        mode_text = "MINI" if self.mode == "mini" else "HUB"
        self.status_label.setText(f"NEXUS [{mode_text}]")

    def _on_status(self, msg):
        self.status_label.setText(msg)

    def closeEvent(self, event):
        event.ignore()
        self.hide()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.pos()

    def mouseMoveEvent(self, event):
        if self._drag_pos:
            self.move(event.globalPosition().toPoint() - self._drag_pos)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
