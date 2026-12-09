"""The card counter must keep counting so 100/200/300/500-card badges fire."""
import sys
import types

import pytest


@pytest.fixture
def tracker_cls(monkeypatch):
    qtcore = types.ModuleType("PyQt6.QtCore")

    class _Timer:
        def __init__(self):
            self.timeout = types.SimpleNamespace(connect=lambda *a: None)

        def start(self, *a):
            pass

        def stop(self):
            pass

    qtcore.QTimer = _Timer
    monkeypatch.setitem(sys.modules, "PyQt6", types.ModuleType("PyQt6"))
    monkeypatch.setitem(sys.modules, "PyQt6.QtCore", qtcore)
    utils_stub = types.ModuleType("Ankimon.utils")
    utils_stub.random_battle_scene = lambda: "bg.png"
    monkeypatch.setitem(sys.modules, "Ankimon.utils", utils_stub)
    sys.modules.pop("Ankimon.pyobj.ankimon_tracker", None)
    from Ankimon.pyobj import ankimon_tracker
    monkeypatch.setattr(ankimon_tracker, "extract_ids_from_file", list)
    monkeypatch.setattr(ankimon_tracker, "random_battle_scene", lambda: "bg.png", raising=False)
    return ankimon_tracker.AnkimonTracker


class FakeSettings(dict):
    def get(self, key, default=None):
        return super().get(key, default if default is not None else 0)

    def set(self, key, value):
        self[key] = value


def make(tracker_cls):
    t = tracker_cls(types.SimpleNamespace(cash=0), FakeSettings())
    t.randomize_battle_scene = lambda: None
    return t


def test_card_counter_keeps_counting(tracker_cls):
    t = make(tracker_cls)
    start = t.card_counter
    for _ in range(10):
        t.review("good")
    assert t.card_counter == start + 10


def test_focus_builds_and_resets(tracker_cls):
    t = make(tracker_cls)
    for _ in range(4):
        t.review("hard")
    assert t.focus == 4
    t.review("again")
    assert t.focus == 0
    assert t.round_had_again


def test_multiplier_still_updates_every_two_cards(tracker_cls):
    t = make(tracker_cls)
    t.review("good")
    t.review("hard")
    assert t.multiplier == pytest.approx(0.75)
