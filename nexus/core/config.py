"""Config — YAML settings management."""
import json
from pathlib import Path

DEFAULT_CONFIG = {
    "nexus": {
        "name": "NEXUS",
        "version": "0.1.0",
        "language": "ru",
    },
    "llm": {
        "model_path": "auto",
        "n_ctx": 4096,
        "n_threads": 8,
        "temperature": 0.7,
        "max_tokens": 1024,
    },
    "ui": {
        "theme": "catppuccin",
        "widget_size": [300, 200],
        "hud_font_size": 12,
        "hotkey": "ctrl+alt+n",
    },
    "daemon": {
        "enabled": True,
        "file_watcher": True,
        "system_monitor": True,
        "watch_dirs": ["~/Desktop", "~/Documents"],
    },
    "notifications": {
        "enabled": True,
        "sound": True,
    },
}


class Config:
    def __init__(self, path: str = None):
        if path is None:
            path = str(Path.home() / ".nexus" / "config.json")
        self._path = Path(path).expanduser()
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._data = self._load()

    def _load(self) -> dict:
        if self._path.exists():
            try:
                return json.loads(self._path.read_text(encoding="utf-8"))
            except Exception:
                pass
        return DEFAULT_CONFIG.copy()

    def save(self):
        self._path.write_text(json.dumps(self._data, indent=2, ensure_ascii=False), encoding="utf-8")

    def get(self, key: str, default=None):
        parts = key.split(".")
        val = self._data
        for p in parts:
            if isinstance(val, dict):
                val = val.get(p)
            else:
                return default
        return val if val is not None else default

    def set(self, key: str, value):
        parts = key.split(".")
        val = self._data
        for p in parts[:-1]:
            if p not in val:
                val[p] = {}
            val = val[p]
        val[parts[-1]] = value
        self.save()
