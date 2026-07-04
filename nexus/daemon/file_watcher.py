"""File watcher — monitors directories for changes."""
import time
import threading
from pathlib import Path
from nexus.core.events import EventBus, Event


class FileWatcher:
    """Simple file watcher using polling (no watchdog dependency)."""

    def __init__(self, bus: EventBus, watch_dirs: list[str] = None, interval: float = 5.0):
        self.bus = bus
        self.watch_dirs = [Path(d).expanduser() for d in (watch_dirs or [])]
        self.interval = interval
        self._running = False
        self._snapshots: dict[str, float] = {}
        self._loop = None

    def start(self):
        self._running = True
        self._take_snapshots()
        # Try to get running loop, or create one
        try:
            self._loop = asyncio.get_running_loop()
        except RuntimeError:
            self._loop = None
        threading.Thread(target=self._watch_loop, daemon=True).start()

    def stop(self):
        self._running = False

    def _take_snapshots(self):
        for d in self.watch_dirs:
            if d.exists():
                for f in d.rglob("*"):
                    if f.is_file():
                        self._snapshots[str(f)] = f.stat().st_mtime

    def _watch_loop(self):
        while self._running:
            time.sleep(self.interval)
            self._check_changes()

    def _emit_sync(self, event: Event):
        """Emit event synchronously (for use in threads)."""
        # Store event for later processing by main loop
        self._pending_events.append(event)

    _pending_events: list[Event] = []

    def _check_changes(self):
        for d in self.watch_dirs:
            if not d.exists():
                continue
            for f in d.rglob("*"):
                if not f.is_file():
                    continue
                path = str(f)
                mtime = f.stat().st_mtime
                old_mtime = self._snapshots.get(path)

                if old_mtime is None:
                    self._pending_events.append(
                        Event(type="file.created", source="file_watcher", payload={"path": path})
                    )
                elif mtime > old_mtime:
                    self._pending_events.append(
                        Event(type="file.modified", source="file_watcher", payload={"path": path})
                    )

                self._snapshots[path] = mtime

            # Check for deleted files
            for path in list(self._snapshots.keys()):
                if not Path(path).exists():
                    self._pending_events.append(
                        Event(type="file.deleted", source="file_watcher", payload={"path": path})
                    )
                    del self._snapshots[path]

    def get_pending_events(self) -> list[Event]:
        """Get and clear pending events."""
        events = self._pending_events.copy()
        self._pending_events.clear()
        return events
