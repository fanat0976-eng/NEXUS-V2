"""NEXUS App — combines agent, widget, HUD, and tray."""
import os
import sys
import signal
import threading
import pystray
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from nexus.core.agent import Agent
from nexus.core.config import Config
from nexus.tools.file_tools import FileTools
from nexus.tools.bash_tool import BashTool
from nexus.tools.system_tool import SystemTool
from nexus.ui.widget import FloatingWidget
from nexus.ui.hud import TerminalHUD
from nexus.ui.tray import create_icon, make_menu
from nexus.daemon.i18n import t, set_lang

PID_FILE = Path.home() / ".nexus" / "nexus.pid"


def kill_previous():
    """Kill previous NEXUS instance if running."""
    if PID_FILE.exists():
        try:
            old_pid = int(PID_FILE.read_text().strip())
            if old_pid != os.getpid():
                os.kill(old_pid, signal.SIGTERM)
                print(f"[*] Killed previous NEXUS (PID {old_pid})")
        except (ProcessLookupError, ValueError):
            pass
        PID_FILE.unlink(missing_ok=True)

    # Kill any hanging python processes with nexus in command line
    try:
        import subprocess
        result = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq python.exe", "/NH"],
            capture_output=True, text=True, timeout=5
        )
        for line in result.stdout.split("\n"):
            if "python" in line.lower():
                parts = line.split()
                if len(parts) >= 2:
                    pid = parts[1]
                    try:
                        check = subprocess.run(
                            ["wmic", "process", "where", f"ProcessId={pid}", "get", "CommandLine"],
                            capture_output=True, text=True, timeout=3
                        )
                        if "nexus" in check.stdout.lower():
                            subprocess.run(["taskkill", "/F", "/PID", pid], capture_output=True, timeout=3)
                            print(f"[*] Killed orphaned NEXUS process {pid}")
                    except Exception:
                        pass
    except Exception:
        pass


def write_pid():
    """Write current PID to file."""
    PID_FILE.parent.mkdir(parents=True, exist_ok=True)
    PID_FILE.write_text(str(os.getpid()))


def cleanup_pid():
    """Remove PID file on exit."""
    PID_FILE.unlink(missing_ok=True)


class NexusApp:
    def __init__(self):
        self.config = Config()
        set_lang(self.config.get("nexus.language", "ru"))

        self.agent = Agent(self.config)
        self.agent.register_tool("file", FileTools())
        self.agent.register_tool("bash", BashTool())
        self.agent.register_tool("system", SystemTool())

        self.widget = None
        self.hud = None
        self.tray = None
        self._tray_state = "ready"

    def run(self):
        # Kill previous instances
        kill_previous()
        write_pid()

        # Start LLM in background
        threading.Thread(target=self._load_model, daemon=True).start()

        # Start tray
        self._start_tray()

        # Start Qt app (blocking)
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)

        self.widget = FloatingWidget(self.agent)
        self.widget.show()

        self.app.exec()

    def _load_model(self):
        if self.agent._started:
            return
        try:
            self.agent.start()
            self._update_tray("ready")
        except Exception as e:
            print(f"NEXUS: {e}")
            self._update_tray("error")

    def _start_tray(self):
        def on_show_widget(icon, item):
            if self.widget:
                self.widget.show()
                self.widget.activateWindow()

        def on_show_hud(icon, item):
            if not self.hud:
                self.hud = TerminalHUD(self.agent)
            self.hud.show()
            self.hud.activateWindow()

        def on_exit(icon, item):
            icon.stop()
            if self.widget:
                self.widget.close()
            if self.hud:
                self.hud.close()
            self.agent.close()
            cleanup_pid()
            sys.exit(0)

        menu = make_menu([
            pystray.MenuItem("NEXUS", None, enabled=False),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(t("settings"), on_show_widget),
            pystray.MenuItem("Terminal", on_show_hud),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(t("exit"), on_exit),
        ])

        self.tray = pystray.Icon("NEXUS", icon=create_icon("ready"), title="NEXUS Agent", menu=menu)
        threading.Thread(target=self.tray.run, daemon=True).start()

    def _update_tray(self, state: str):
        self._tray_state = state
        if self.tray:
            self.tray.icon = create_icon(state)


def main():
    app = NexusApp()
    app.run()
