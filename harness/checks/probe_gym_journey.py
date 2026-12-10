"""Play the Gym Journey and fainting recovery through the real game code."""

import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from harness.driver import Driver

driver = Driver(
    seed={"main": {"species": "Pikachu", "level": 20, "moves": ["Thunder Shock"]}},
    first_encounter=False,
    settings_overrides={"battle.cards_per_round": 1, "battle.smart_battle": False,
                        "battle.automatic_battle": 2},
)
from Ankimon import journey_mode
from Ankimon.functions import encounter_functions as enc
from Ankimon.functions import journey, recovery

s = driver.services
db = s.db
main, enemy = s.main_pokemon, s.enemy_pokemon
first_id = str(main.individual_id)


def add_teammate(level):
    row = dict(db.get_pokemon(first_id))
    row.update(individual_id=str(uuid.uuid4()), level=level)
    row.pop("is_main", None)
    db.save_pokemon(row)
    return row["individual_id"]


def enemy_faints():
    enemy.hp = 0
    s.tracker.faint_processed = False
    enc.handle_enemy_faint(main, enemy, set(), None, None, s.reviewer, s.logger, s.achievements)


def main_faints():
    main.hp = 0
    enc.handle_main_pokemon_faint(main, enemy, None, s.reviewer, s.translator)


driver.set_enemy(species="Rattata", level=5)

# One Pokemon: it gets straight back up.
main_faints()
assert journey_mode.load_resting() == {}, "a lone Pokemon must not rest"
assert str(main.individual_id) == first_id and main.hp == main.max_hp

second = add_teammate(18)
third = add_teammate(16)

# A story fight uses the trainer's team, and fainting switches mid-fight.
assert journey_mode.start_fight() is True
state = journey_mode.load_state()
team = state["fight"]["team"]
assert enemy.name.lower() == team[0]["species"], (enemy.name, team)
assert enemy.level == team[0]["level"]
# The ID drives the name and sprite on screen, so it must be the right species.
from Ankimon.functions.pokedex_functions import search_pokedex, search_pokedex_by_id

assert str(search_pokedex_by_id(enemy.id)).lower() == team[0]["species"], enemy.id

# Every Pokemon any trainer can use resolves to its own Pokedex entry.
from Ankimon.functions import journey_cast

def _name(member):
    if isinstance(member, str):
        return member
    return member["species"] if isinstance(member, dict) else member[0]


species = {_name(m) for st in journey.STAGES for m in st["team"]}
for person in list(journey_cast.RIVALS) + list(journey_cast.TRAINERS):
    species |= {_name(m) for m in person.get("team", [])}
for line in journey.STARTER_LINES.values():
    if isinstance(line, (list, tuple)):
        species |= {_name(m) for m in line}
for name in sorted(n for n in species if not n.startswith("@")):  # @ = rival starter slot
    number = search_pokedex(name, "actual_id")
    assert number and str(search_pokedex_by_id(int(number))).lower() == name, (name, number)
enemy_before = enemy.name
main_faints()
assert str(main.individual_id) == second, "the next Pokemon should step in"
assert main.hp == main.max_hp and enemy.name == enemy_before
assert journey_mode.fight_active(), "the story fight carries on"
assert journey_mode.is_resting(first_id)

# Every answered card shortens the rest.
before = journey_mode.load_resting()[first_id]
driver.answer(3)
assert journey_mode.load_resting().get(first_id) == before - 1

# Beat the trainer's whole team.
for _ in range(len(team)):
    enemy_faints()
state = journey_mode.load_state()
assert state["wins"] == ["rival1"] and state["stage"] == 1 and state["fight"] is None, state
assert journey_mode.start_fight() is False, "wild Pokemon come first"

# Wild Pokemon count toward the next challenger.
needed = journey.wild_remaining(state)
driver.set_enemy(species="Rattata", level=5)
enemy_faints()
assert journey.wild_remaining(journey_mode.load_state()) == needed - 1

# Winning a gym awards its badge.
state = journey_mode.load_state()
state["wild_seen"] = state["wild_needed"]
journey_mode.save_state(state)
journey_mode.save_resting({})
assert journey_mode.start_fight() is True
for _ in range(len(journey_mode.load_state()["fight"]["team"])):
    enemy_faints()
badge = journey.BADGE_IDS["Stone Badge"]
assert s.achievements[str(badge)] is True, "Stone Badge should be in the achievements"

# The whole party down: the fight is lost and someone gets back up early.
state = journey_mode.load_state()
state["wild_seen"] = state["wild_needed"]
journey_mode.save_state(state)
assert journey_mode.start_fight() is True
active = str(main.individual_id)
others = [i for i in (first_id, second, third) if i != active]
journey_mode.save_resting({others[0]: 3, others[1]: 9})
main_faints()
assert not journey_mode.fight_active(), "no one left standing"
assert str(main.individual_id) == others[0]
assert journey_mode.load_state()["stage"] == 2, "the stage stays open"

# A save from before the database: progress and badge numbers carry over.
from Ankimon.resources import user_path

old_file = user_path / "journey.json"
assert not old_file.exists(), f"refusing to overwrite {old_file}"
db.execute("DELETE FROM user_data WHERE key = ?", (journey_mode.JOURNEY_KEY,))
db.execute("DELETE FROM badges WHERE badge_id = ?", (str(badge),))
s.achievements[str(badge)] = False
db.save_badge("68", {"id": 68, "achieved": True})
s.achievements["68"] = True
old = journey.default_state()
old.update(stage=2, wins=["rival1", "roxanne"], badges=["Stone Badge"])
journey.save_state(str(old_file), old)
try:
    journey_mode.setup()
finally:
    old_file.unlink()
assert journey_mode.load_state()["stage"] == 2
stored = {str(b["badge_id"]) for b in db.get_all_badges()}
assert str(badge) in stored and "68" not in stored, stored

# A revive clears the wait.
resting = journey_mode.load_resting()
assert recovery.use_item(resting, active, "revive")

print("probe_gym_journey: OK")

# Every badge hands out its stone exactly once.
from Ankimon import journey_mode as _jm
from Ankimon.services import services as _svc

_svc.db.set_user_data(_jm.STONES_KEY, [])
before = (_svc.db.get_item("moon-stone") or {}).get("quantity", 0)
assert _jm._give_stone("Stone Badge") == "moon-stone"
assert _jm._give_stone("Stone Badge") is None
assert _svc.db.get_item("moon-stone")["quantity"] == before + 1
print("badge stones: OK")
