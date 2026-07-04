"""NEXUS App — combines agent, widget, HUD, and tray."""
import sys
import threading
import pystray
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
