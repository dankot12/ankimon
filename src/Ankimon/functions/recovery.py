"""Fainted Pokemon rest for a number of answered cards before they can fight again.

Pure logic (no Anki imports) so it can be unit tested. The state is a dict of
individual_id -> cards left to wait.
"""
import json

REST_CARDS = 20
BERRY_CARDS = 10
POTION_CARDS = 15
PARTY_SIZE = 6

REVIVES = ("revive", "max-revive")
DRINKS = ("berry-juice", "fresh-water", "soda-pop", "lemonade", "moomoo-milk",
          "energy-powder", "energy-root", "full-restore")


def load(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return {str(k): int(v) for k, v in json.load(f).items() if int(v) > 0}
    except (OSError, ValueError, TypeError, AttributeError):
        return {}


def save(path, resting):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(resting, f)


def item_value(item):
    """Cards an item takes off the wait; 0 if it doesn't help a fainted Pokemon."""
    if item in REVIVES:
        return REST_CARDS
    if item.endswith("potion") or item in DRINKS:
        return POTION_CARDS
    if item.endswith("-berry"):
        return BERRY_CARDS
    return 0


def cards_left(resting, pokemon_id):
    return resting.get(pokemon_id, 0)


def tick(resting):
    """One card answered. Returns the ids that just finished resting."""
    done = []
    for pid in list(resting):
        resting[pid] -= 1
        if resting[pid] <= 0:
            del resting[pid]
            done.append(pid)
    return done


def use_item(resting, pokemon_id, item):
    """Apply an item to a resting Pokemon. Returns True if the item was used up."""
    value = item_value(item)
    if not value or pokemon_id not in resting:
        return False
    resting[pokemon_id] -= value
    if resting[pokemon_id] <= 0:
        del resting[pokemon_id]
    return True


def party(collection, team_ids):
    """Your fighting six: the chosen team first, then your highest levels."""
    by_id = {p["individual_id"]: p for p in collection if p.get("individual_id")}
    chosen = [by_id[i] for i in team_ids if i in by_id]
    others = sorted((p for i, p in by_id.items() if i not in team_ids),
                    key=lambda p: -int(p.get("level", 1)))
    return (chosen + others)[:PARTY_SIZE]


def faint(resting, fainted_id, collection, team_ids, trainer_fight=False):
    """Handle the active Pokemon fainting.

    Returns (kind, pokemon):
      "alone"  - it's your only Pokemon, so it gets straight back up
      "switch" - pokemon steps in
      "wiped"  - nobody is standing; pokemon (the closest to recovering) is revived
    In a trainer fight only your party of six can step in.
    """
    others = [p for p in collection
              if p.get("individual_id") and p["individual_id"] != fainted_id]
    if not others:
        resting.pop(fainted_id, None)
        return "alone", None
    resting[fainted_id] = REST_CARDS
    six = party(collection, team_ids)
    bench = six if trainer_fight else six + others
    for p in bench:
        pid = p["individual_id"]
        if pid != fainted_id and pid not in resting:
            return "switch", p
    pool = six if trainer_fight else others + six
    best = min(pool, key=lambda p: resting.get(p["individual_id"], 0))
    resting.pop(best["individual_id"], None)
    return "wiped", best
