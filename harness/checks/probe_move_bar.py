"""The move picked on the move bar is used every round; the journey label tracks progress."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from harness.driver import Driver

d = Driver(
    seed={
        "main": {
            "species": "Eevee",
            "level": 40,
            "moves": ["swift", "tackle", "quickattack", "bite"],
        }
    },
    first_encounter=False,
    settings_overrides={"battle.cards_per_round": 1, "battle.automatic_battle": 1},
)

try:
    import aqt.qt  # noqa: F401
except ImportError:  # CI's no-Qt tier: only the widget class needs real Qt
    from unittest.mock import MagicMock

    qt = MagicMock(QWidget=object)
    sys.modules["aqt"] = MagicMock(mw=None, qt=qt)
    sys.modules["aqt.qt"] = qt

from Ankimon.pyobj import move_bar

d.set_enemy(species="Snorlax", level=60)


def used(rounds=4):
    d.set_enemy(species="Snorlax", level=60)
    s = d.services
    s.main_pokemon.hp = s.main_pokemon.max_hp
    return [
        e["user_move"]
        for _ in range(rounds)
        for e in d.answer("good")
        if e["type"] == "battle"
    ]


assert move_bar.choose_move(3)
moves = used()
assert moves and set(moves) == {"bite"}, moves
assert move_bar.choose_move(1)
moves = used()
assert moves and set(moves) == {"tackle"}, moves
assert move_bar.choose_move(1)  # picking it again goes back to automatic
assert move_bar.picked_move() is None
assert len(set(used(12))) > 1
assert not move_bar.choose_move(7)

from Ankimon import journey_mode

state = journey_mode.load_state()
state["wild_needed"], state["wild_seen"] = 25, 5
assert "20 wild battles" in move_bar.journey_label(state)
state["wild_seen"] = 25
assert "Challenge Next" in move_bar.journey_label(state)
print("probe_move_bar: OK")
