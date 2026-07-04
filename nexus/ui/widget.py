"""Floating widget — small always-on-top chat window."""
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
    def __init__(self, agent):
        super().__init__()
        self.agent = agent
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
        self.setFixedSize(320, 240)
        self.setStyleSheet(STYLESHEET)
        self._drag_pos = None
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(4)

        # Header
        header = QHBoxLayout()
        self.status_label = QLabel("NEXUS")
        self.status_label.setStyleSheet(f"color: {COLORS['blue']}; font-weight: bold;")
        header.addWidget(self.status_label)
        header.addStretch()
        layout.addLayout(header)

        # Output
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setMaximumHeight(120)
        layout.addWidget(self.output)

        # Input
        row = QHBoxLayout()
        self.input = QLineEdit()
        self.input.setPlaceholderText("Ask NEXUS...")
        self.input.returnPressed.connect(self._send)
        row.addWidget(self.input)

        self.send_btn = QPushButton(">")
        self.send_btn.setFixedSize(30, 30)
        self.send_btn.clicked.connect(self._send)
        row.addWidget(self.send_btn)
        layout.addLayout(row)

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
        self.status_label.setText("NEXUS")

    def _on_error(self, msg):
        self.output.append(f"<b style='color:{COLORS['red']}'>Error:</b> {msg}")
        self.send_btn.setEnabled(True)
        self.status_label.setText("NEXUS")

    def _on_status(self, msg):
        self.status_label.setText(msg)

    def closeEvent(self, event):
        """Hide instead of close — keep in tray."""
        event.ignore()
        self.hide()

    # Drag support
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.pos()

    def mouseMoveEvent(self, event):
        if self._drag_pos:
            self.move(event.globalPosition().toPoint() - self._drag_pos)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
