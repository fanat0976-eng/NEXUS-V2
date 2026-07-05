"""NEXUS V2 App — simple tray with Exit, widget Hub/Mini toggle."""
import os
import sys
import signal
import threading
from pathlib import Path
from PyQt6.QtWidgets import QApplication, QSystemTrayIcon, QMenu
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor, QFont
from PyQt6.QtCore import Qt
from nexus.core.agent import Agent
from nexus.core.config import Config
from nexus.tools.file_tools import FileTools
from nexus.tools.bash_tool import BashTool
from nexus.tools.system_tool import SystemTool
from nexus.tools.browser_tool import BrowserTool
from nexus.tools.smart_home import SmartHomeTool
from nexus.tools.clipboard_tool import ClipboardTool
from nexus.tools.screenshot_tool import ScreenshotTool
from nexus.tools.network_tool import NetworkTool
from nexus.tools.datetime_tool import DateTimeTool
from nexus.tools.focuz_tool import FocuZTool
from nexus.tools.daemon_tool import DaemonTool
from nexus.skills.brainstorm import BrainstormSkill
from nexus.skills.plan import PlanSkill
from nexus.skills.tdd import TDDSkill
from nexus.skills.review import ReviewSkill
from nexus.skills.debug import DebugSkill
from nexus.daemon.file_watcher import FileWatcher
from nexus.daemon.i18n import set_lang
from nexus.ui.widget import FloatingWidget
from nexus.ui.hud import TerminalHUD
from nexus.ui.hotkey import HotkeyManager
from nexus.core.events import EventBus

PID_FILE = Path.home() / ".nexus" / "nexus.pid"


def kill_previous():
    if PID_FILE.exists():
        try:
            old_pid = int(PID_FILE.read_text().strip())
            if old_pid != os.getpid():
                import subprocess
                subprocess.run(["taskkill", "/F", "/PID", str(old_pid)], capture_output=True, timeout=3)
        except Exception:
            pass
        PID_FILE.unlink(missing_ok=True)


def write_pid():
    PID_FILE.parent.mkdir(parents=True, exist_ok=True)
    PID_FILE.write_text(str(os.getpid()))


def cleanup_pid():
    PID_FILE.unlink(missing_ok=True)


def create_q_icon(color: str = "#a6e3a1") -> QIcon:
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setBrush(QColor(color))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(4, 4, 56, 56, 12, 12)
    painter.setPen(QColor("#1e1e2e"))
    font = QFont("Arial", 28, QFont.Weight.Bold)
    painter.setFont(font)
    painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "N")
    painter.end()
    return QIcon(pixmap)


class NexusApp:
    def __init__(self):
        self.config = Config()
        set_lang(self.config.get("nexus.language", "ru"))

        self.agent = Agent(self.config)
        self.agent.register_tool("file", FileTools())
        self.agent.register_tool("bash", BashTool())
        self.agent.register_tool("system", SystemTool())
        self.agent.register_tool("browser", BrowserTool())
        self.agent.register_tool("smart_home", SmartHomeTool())
        self.agent.register_tool("clipboard", ClipboardTool())
        self.agent.register_tool("screenshot", ScreenshotTool())
        self.agent.register_tool("network", NetworkTool())
        self.agent.register_tool("datetime", DateTimeTool())
        self.agent.register_tool("focuz", FocuZTool())
        self.agent.register_tool("daemon", DaemonTool())

        self.agent.register_skill("brainstorm", BrainstormSkill())
        self.agent.register_skill("plan", PlanSkill())
        self.agent.register_skill("tdd", TDDSkill())
        self.agent.register_skill("review", ReviewSkill())
        self.agent.register_skill("debug", DebugSkill())

        self.widget = None
        self.hud = None
        self.tray = None
        self.hotkey = HotkeyManager()
        self.bus = EventBus()
        self._widget_mode = "mini"  # mini or hub

    def run(self):
        kill_previous()
        write_pid()

        # Start LLM in background
        threading.Thread(target=self._load_model, daemon=True).start()

        # Start file watcher
        self.file_watcher = FileWatcher(
            bus=self.bus,
            watch_dirs=[str(Path.home() / "Desktop"), str(Path.home() / "Documents")]
        )
        self.file_watcher.start()

        # Start Qt app
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)

        # Create system tray (only Exit)
        self._setup_tray()

        # Create floating widget (mini mode)
        self.widget = FloatingWidget(self.agent, mode="mini")
        self.widget.show()

        # Register hotkey to toggle Hub/Mini
        self.hotkey.register("ctrl+alt+n", self._toggle_mode)
        self.hotkey.start()

        # Run Qt event loop
        self.app.exec()

    def _load_model(self):
        if self.agent._started:
            return
        try:
            self.agent.start()
            if self.tray:
                self.tray.setIcon(create_q_icon("#a6e3a1"))
                self.tray.setToolTip("NEXUS — Ready")
        except Exception as e:
            print(f"NEXUS: {e}")
            if self.tray:
                self.tray.setIcon(create_q_icon("#f38ba8"))
                self.tray.setToolTip(f"NEXUS — Error: {e}")

    def _setup_tray(self):
        self.tray = QSystemTrayIcon(create_q_icon("#89b4fa"), self.app)
        self.tray.setToolTip("NEXUS — Loading...")

        menu = QMenu()
        exit_action = menu.addAction("Exit")
        exit_action.triggered.connect(self._exit)

        self.tray.setContextMenu(menu)
        self.tray.show()

    def _toggle_mode(self):
        """Toggle between mini (chat) and hub (full terminal)."""
        if self._widget_mode == "mini":
            # Switch to hub
            if self.widget:
                self.widget.hide()
            self.hub = TerminalHUD(self.agent)
            self.hub.show()
            self.hub.activateWindow()
            self.hub.raise_()
            self._widget_mode = "hub"
        else:
            # Switch to mini
            if self.hub:
                self.hub.hide()
            if not self.widget:
                self.widget = FloatingWidget(self.agent, mode="mini")
            self.widget.show()
            self.widget.activateWindow()
            self.widget.raise_()
            self._widget_mode = "mini"

    def _exit(self):
        if self.widget:
            self.widget.hide()
        if self.hud:
            self.hud.close()
        if hasattr(self, 'hub') and self.hub:
            self.hub.close()
        if hasattr(self, 'file_watcher'):
            self.file_watcher.stop()
        self.agent.close()
        cleanup_pid()
        self.app.quit()


def main():
    app = NexusApp()
    app.run()
