"""Hotkey — global keyboard shortcuts."""
import threading
from pynput import keyboard


class HotkeyManager:
    """Register global hotkeys (Windows only)."""

    def __init__(self):
        self._hotkeys = {}
        self._listener = None

    def register(self, keys: str, callback):
        """Register a hotkey. Keys format: 'ctrl+alt+n'"""
        self._hotkeys[keys] = callback

    def start(self):
        """Start listening for hotkeys."""
        if not self._hotkeys:
            return

        def on_press(key):
            for hotkey_str, callback in self._hotkeys.items():
                if self._match_hotkey(key, hotkey_str):
                    try:
                        callback()
                    except Exception:
                        pass

        self._listener = keyboard.Listener(on_press=on_press)
        self._listener.daemon = True
        self._listener.start()

    def stop(self):
        if self._listener:
            self._listener.stop()

    def _match_hotkey(self, key, hotkey_str: str) -> bool:
        """Check if pressed key matches hotkey combination."""
        parts = hotkey_str.lower().split("+")
        key_name = str(key).replace("Key.", "").lower()

        # Simple matching for common keys
        key_map = {
            "ctrl": "ctrl_l",
            "alt": "alt_l",
            "shift": "shift_l",
            "win": "cmd",
        }

        for part in parts:
            mapped = key_map.get(part, part)
            if mapped not in key_name and part not in key_name:
                return False
        return True
