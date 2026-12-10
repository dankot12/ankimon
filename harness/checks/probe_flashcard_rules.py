"""Right rounds attack (and sometimes dodge); a round with "Again" misses and gets hit."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from harness.driver import Driver

d = Driver(seed={"main": {"species": "Snorlax", "level": 60, "moves": ["tackle"]}},
           first_encounter=False,
           settings_overrides={"battle.cards_per_round": 2, "battle.automatic_battle": 1,
                               "battle.flashcard_rules": True})


def round_of(first, second):
    d.set_enemy(species="Snorlax", level=60, moves=["tackle"])
    s = d.services
    s.main_pokemon.hp = s.main_pokemon.max_hp
    events = d.answer(first) + d.answer(second)
    errors = [e for e in events if e["type"] == "error"]
    assert not errors, errors
    return [e for e in events if e["type"] == "battle"][-1]


d.answer("good"), d.answer("good")  # the first turn of an encounter
right = [round_of("good", "good") for _ in range(30)]
assert all(e["user_move"] == "tackle" for e in right), right[0]
enemy_moves = {e["enemy_move"] for e in right}
assert enemy_moves == {"tackle", "splash"}, enemy_moves  # sometimes dodged

# One "Again" anywhere in the round is enough, whichever card it was.
for order in (("again", "good"), ("good", "again")):
    for _ in range(6):
        e = round_of(*order)
        assert e["user_move"] == "splash" and e["dmg_to_enemy"] == 0, e
        assert e["enemy_move"] == "tackle", e

# The miss does not carry into the next round.
assert round_of("good", "good")["user_move"] == "tackle"
print("probe_flashcard_rules: OK")
