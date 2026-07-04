"""Event bus — async pub/sub for NEXUS daemon."""
import asyncio
import time
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class Event:
    type: str
    source: str
    payload: dict = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)
    id: str = ""

    def __post_init__(self):
        if not self.id:
            raw = f"{self.type}:{self.source}:{int(self.timestamp * 1000)}"
            self.id = __import__("hashlib").md5(raw.encode()).hexdigest()[:12]


class EventBus:
    def __init__(self, dedup_window: float = 2.0, max_history: int = 100):
        self._subscribers: list[tuple[str, Callable]] = []
        self._dedup_window = dedup_window
        self._recent: dict[str, float] = {}
        self._history: list[Event] = []
        self._max_history = max_history

    async def emit(self, event: Event) -> bool:
        now = time.time()
        dedup_key = f"{event.type}:{event.source}"
        if dedup_key in self._recent and now - self._recent[dedup_key] < self._dedup_window:
            return False
        self._recent[dedup_key] = now

        self._history.append(event)
        if len(self._history) > self._max_history:
            self._history = self._history[-self._max_history:]

        for pattern, handler in self._subscribers:
            if self._match(pattern, event.type):
                try:
                    await handler(event)
                except Exception as e:
                    print(f"Event handler error: {e}")
        return True

    def subscribe(self, pattern: str, handler: Callable):
        self._subscribers.append((pattern, handler))

    def history(self, limit: int = 50) -> list[Event]:
        return self._history[-limit:]

    def stats(self) -> dict:
        return {
            "subscribers": len(self._subscribers),
            "history_size": len(self._history),
            "recent_events": len(self._recent),
        }

    @staticmethod
    def _match(pattern: str, event_type: str) -> bool:
        if pattern == "*":
            return True
        if "*" not in pattern:
            return pattern == event_type
        return event_type.startswith(pattern.rstrip("*"))
