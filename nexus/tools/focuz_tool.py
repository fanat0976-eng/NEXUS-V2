"""FocuZ tool — Pomodoro timer integration."""
import time
import threading
from enum import Enum


class Phase(Enum):
    IDLE = "idle"
    WORK = "work"
    REST = "rest"
    LONG_REST = "long_rest"
    PAUSED = "paused"


class PomodoroTimer:
    """Simplified Pomodoro timer for NEXUS."""

    def __init__(self, work_min=25, rest_min=5, long_rest_min=15, sessions=4):
        self.work_sec = work_min * 60
        self.rest_sec = rest_min * 60
        self.long_rest_sec = long_rest_min * 60
        self.total_sessions = sessions

        self.phase = Phase.IDLE
        self.remaining = 0
        self.current_session = 0
        self.total_work_today = 0
        self.total_sessions_today = 0

        self._running = False
        self._thread = None
        self._lock = threading.Lock()

    def start(self):
        if self._running:
            return "Timer already running"
        self._running = True
        self.current_session = 1
        self.phase = Phase.WORK
        self.remaining = self.work_sec
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        return f"Pomodoro started: {self.work_sec // 60} min work session"

    def pause(self):
        with self._lock:
            if self.phase in (Phase.WORK, Phase.REST, Phase.LONG_REST):
                self._prev_phase = self.phase
                self.phase = Phase.PAUSED
                return "Timer paused"
        return "Timer not running"

    def resume(self):
        with self._lock:
            if self.phase == Phase.PAUSED:
                self.phase = self._prev_phase
                return "Timer resumed"
        return "Timer not paused"

    def stop(self):
        self._running = False
        with self._lock:
            self.phase = Phase.IDLE
            self.remaining = 0
        return "Timer stopped"

    def status(self):
        return {
            "phase": self.phase.value,
            "remaining": self.remaining,
            "time_str": self._time_str(),
            "session": self.current_session,
            "total_sessions": self.total_sessions_today,
            "work_today": self.total_work_today,
        }

    def _time_str(self):
        mins = abs(self.remaining) // 60
        secs = abs(self.remaining) % 60
        sign = "-" if self.remaining < 0 else ""
        return f"{sign}{mins:02d}:{secs:02d}"

    def _loop(self):
        while self._running:
            with self._lock:
                if self.phase == Phase.PAUSED:
                    pass
                elif self.phase in (Phase.WORK, Phase.REST, Phase.LONG_REST):
                    if self.remaining > 0:
                        self.remaining -= 1
                        if self.phase == Phase.WORK:
                            self.total_work_today += 1
                    if self.remaining <= 0:
                        self._on_phase_end()
            time.sleep(1)

    def _on_phase_end(self):
        if self.phase == Phase.WORK:
            self.total_sessions_today += 1
            if self.current_session >= self.total_sessions:
                self.phase = Phase.LONG_REST
                self.remaining = self.long_rest_sec
                self.current_session = 0
            else:
                self.phase = Phase.REST
                self.remaining = self.rest_sec
        elif self.phase in (Phase.REST, Phase.LONG_REST):
            self.current_session += 1
            self.phase = Phase.WORK
            self.remaining = self.work_sec


class FocuZTool:
    description = "Pomodoro timer: start, pause, resume, stop, status"

    def __init__(self):
        self.timer = PomodoroTimer()

    def execute(self, action: str = "status", **kwargs) -> dict:
        try:
            if action == "start":
                msg = self.timer.start()
                return {"status": "ok", "message": msg, **self.timer.status()}

            elif action == "pause":
                msg = self.timer.pause()
                return {"status": "ok", "message": msg, **self.timer.status()}

            elif action == "resume":
                msg = self.timer.resume()
                return {"status": "ok", "message": msg, **self.timer.status()}

            elif action == "stop":
                msg = self.timer.stop()
                return {"status": "ok", "message": msg}

            elif action == "status":
                return {"status": "ok", **self.timer.status()}

            elif action == "set":
                work = kwargs.get("work", 25)
                rest = kwargs.get("rest", 5)
                self.timer = PomodoroTimer(work_min=work, rest_min=rest)
                return {"status": "ok", "message": f"Timer set: {work}min work, {rest}min rest"}

            return {"status": "error", "error": f"Unknown action: {action}"}
        except Exception as e:
            return {"status": "error", "error": str(e)}
