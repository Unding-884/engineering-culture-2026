from app import archive
from app.archive import WINDOW_SECONDS, RecentWindow


def test_observe_returns_average_every_third_call(monkeypatch):
    monkeypatch.setattr(archive.time, "monotonic", lambda: 100.0)
    win = RecentWindow()

    assert win.observe(2) is None
    assert win.observe(4) is None
    assert win.observe(6) == 3.0


def test_observe_does_not_crash_after_window_rotates(monkeypatch):
    now = 100.0
    monkeypatch.setattr(archive.time, "monotonic", lambda: now)
    win = RecentWindow()

    assert win.observe(10) is None
    assert win.observe(20) is None

    # Advance past WINDOW_SECONDS right before the 3rd call (post-reset empty window).
    now += WINDOW_SECONDS + 1
    assert win.observe(30) is None

    # Subsequent calls in the new window accumulate and average normally.
    assert win.observe(4) is None
    assert win.observe(6) is None
    assert win.observe(8) == 5.0
