"""Notifications — Windows toast + sounds."""
import winsound
import threading


def notify(title: str, message: str, sound: bool = True):
    """Send Windows toast notification."""
    if sound:
        threading.Thread(target=_beep, daemon=True).start()
    try:
        from plyer import notification
        notification.notify(title=title, message=message, timeout=5)
    except Exception:
        pass


def _beep():
    try:
        winsound.Beep(800, 300)
        import time
        time.sleep(0.15)
        winsound.Beep(1000, 300)
    except Exception:
        pass


def beep_short():
    try:
        winsound.Beep(600, 150)
    except Exception:
        pass
