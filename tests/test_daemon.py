"""Tests for NEXUS daemon — events, file watcher, system monitor."""
import asyncio
import pytest
import tempfile
import os
from nexus.core.events import EventBus, Event
from nexus.daemon.file_watcher import FileWatcher


# === EventBus Tests ===

@pytest.mark.asyncio
async def test_event_bus_emit():
    bus = EventBus()
    event = Event(type="test.event", source="test")
    result = await bus.emit(event)
    assert result is True
    assert len(bus.history()) == 1


@pytest.mark.asyncio
async def test_event_bus_dedup():
    bus = EventBus(dedup_window=5.0)
    event = Event(type="test.event", source="test")
    r1 = await bus.emit(event)
    r2 = await bus.emit(event)
    assert r1 is True
    assert r2 is False


@pytest.mark.asyncio
async def test_event_bus_subscribe():
    bus = EventBus()
    received = []

    async def handler(event):
        received.append(event)

    bus.subscribe("test.*", handler)
    await bus.emit(Event(type="test.event", source="test"))
    assert len(received) == 1


@pytest.mark.asyncio
async def test_event_bus_wildcard():
    bus = EventBus()
    received = []

    async def handler(event):
        received.append(event)

    bus.subscribe("*", handler)
    await bus.emit(Event(type="a", source="s"))
    await bus.emit(Event(type="b", source="s"))
    assert len(received) == 2


@pytest.mark.asyncio
async def test_event_bus_stats():
    bus = EventBus()
    await bus.emit(Event(type="test", source="s"))
    stats = bus.stats()
    assert stats["history_size"] == 1


@pytest.mark.asyncio
async def test_event_bus_history_limit():
    bus = EventBus(max_history=5)
    for i in range(10):
        await bus.emit(Event(type=f"test.{i}", source="s"))
    assert len(bus.history()) == 5


@pytest.mark.asyncio
async def test_event_bus_handler_error():
    """Handler error should not crash bus."""
    bus = EventBus()

    async def bad_handler(event):
        raise ValueError("boom")

    bus.subscribe("test.*", bad_handler)
    result = await bus.emit(Event(type="test", source="s"))
    assert result is True


# === FileWatcher Tests ===

def test_file_watcher_init():
    bus = EventBus()
    watcher = FileWatcher(bus, watch_dirs=["/tmp"])
    assert watcher.interval == 5.0


def test_file_watcher_snapshot():
    bus = EventBus()
    with tempfile.TemporaryDirectory() as td:
        # Create a file
        test_file = os.path.join(td, "test.txt")
        with open(test_file, "w") as f:
            f.write("hello")

        watcher = FileWatcher(bus, watch_dirs=[td])
        watcher._take_snapshots()
        assert len(watcher._snapshots) == 1


def test_file_watcher_detect_new():
    """Should detect new files."""
    bus = EventBus()
    with tempfile.TemporaryDirectory() as td:
        watcher = FileWatcher(bus, watch_dirs=[td])
        watcher._take_snapshots()

        # Create new file
        test_file = os.path.join(td, "new.txt")
        with open(test_file, "w") as f:
            f.write("new")

        # Check changes
        watcher._check_changes()
        events = watcher.get_pending_events()
        assert len(events) >= 1
        assert events[0].type == "file.created"


def test_file_watcher_detect_modified():
    """Should detect modified files."""
    bus = EventBus()
    with tempfile.TemporaryDirectory() as td:
        test_file = os.path.join(td, "test.txt")
        with open(test_file, "w") as f:
            f.write("hello")

        watcher = FileWatcher(bus, watch_dirs=[td])
        watcher._take_snapshots()

        import time
        time.sleep(0.1)

        # Modify file
        with open(test_file, "w") as f:
            f.write("modified")

        watcher._check_changes()
        events = watcher.get_pending_events()
        assert any(e.type == "file.modified" for e in events)


def test_file_watcher_detect_deleted():
    """Should detect deleted files."""
    bus = EventBus()
    with tempfile.TemporaryDirectory() as td:
        test_file = os.path.join(td, "test.txt")
        with open(test_file, "w") as f:
            f.write("hello")

        watcher = FileWatcher(bus, watch_dirs=[td])
        watcher._take_snapshots()
        assert len(watcher._snapshots) == 1

        os.unlink(test_file)
        watcher._check_changes()
        events = watcher.get_pending_events()
        assert any(e.type == "file.deleted" for e in events)
        assert len(watcher._snapshots) == 0
