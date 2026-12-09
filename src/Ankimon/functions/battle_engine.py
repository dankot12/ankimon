"""Pure, Anki-independent battle resolution logic.

Extracted from the reviewer hook in ``__init__.py`` so the damage/status
math can be unit tested without mocking Qt/Anki. No ``aqt``/``global``
state here on purpose - callers own and thread their own state
(``battle_status``, ``slp_counter``) through these functions.
"""
import random
from dataclasses import dataclass, field

from ..business import bP_none_moves, get_multiplier_stats
from .battle_functions import calc_atk_dmg, get_effectiveness, status_effect
from .pokedex_functions import find_details_move


def resolve_status_effect(pokemon_obj, move, slp_counter, msg, acc):
    """Apply an active battle status (par/brn/psn/tox/frz/slp) before a move resolves.

    Thin wrapper around ``battle_functions.status_effect`` - kept here so
    all battle-round logic has one entry point.
    """
    return status_effect(pokemon_obj, move, slp_counter, msg, acc)


def resolve_status_move(move_name, actor_stats, target_stats, actor_name, target_name,
                         msg, battle_status, slp_counter):
    """Apply a status move's stat boosts / inflicted status.

    Returns (msg, battle_status, slp_counter). ``actor_stats``/``target_stats``
    are mutated in place (same as the legacy behaviour), matching how the
    caller mutates ``PokemonObject.stats`` dicts today.
    """
    move = find_details_move(move_name)
    target = move.get("target")
    boosts = move.get("boosts", {}) or {}
    move_stat = move.get("status", None)
    secondary = move.get("secondary", None)

    if move_stat is not None:
        battle_status = move_stat
    if secondary is not None:
        secondary_status = secondary.get("status")
        if secondary_status is not None and random.random() < secondary.get("chance", 0) / 100:
            battle_status = secondary_status
    if battle_status == "slp":
        slp_counter = random.randint(1, 3)

    if target == "self":
        for boost, stage in boosts.items():
            multiplier = get_multiplier_stats(stage)
            actor_stats[boost] = actor_stats.get(boost, 0) * multiplier
            msg += f" {actor_name.capitalize()}'s "
            if stage < 0:
                msg += f"{boost.capitalize()} decreased."
            elif stage > 0:
                msg += f"{boost.capitalize()} increased."
    elif target in ("normal", "allAdjacentFoes"):
        for boost, stage in boosts.items():
            multiplier = get_multiplier_stats(stage)
            target_stats[boost] = target_stats.get(boost, 0) * multiplier
            msg += f" {target_name.capitalize()}'s "
            if stage < 0:
                msg += f"{boost.capitalize()} decreased."
            elif stage > 0:
                msg += f"{boost.capitalize()} increased."

    return msg, battle_status, slp_counter


def apply_secondary_status(move, battle_status, slp_counter):
    """Roll a damaging move's secondary status-inflict chance, if any.

    Returns (battle_status, slp_counter).
    """
    move_stat = move.get("status", None)
    secondary = move.get("secondary", None)
    if secondary is None:
        return battle_status, slp_counter

    target = move.get("target")
    secondary_status = secondary.get("status")
    if target in ("normal", "allAdjacentFoes"):
        if move_stat is not None:
            battle_status = move_stat
        if secondary_status is not None and random.random() < secondary.get("chance", 0) / 100:
            battle_status = secondary_status
    if battle_status == "slp":
        slp_counter = random.randint(1, 3)

    return battle_status, slp_counter


def resolve_damage_move(move, level, multiplier, atk_stat, def_stat, attacker_type, defender_type, critRatio=1):
    """Compute damage for a Physical/Special move, including the base-power-less case.

    Returns the integer damage dealt (>= 0). Callers are responsible for
    clamping a landed hit to a minimum of 1 damage, matching existing
    battle-round behaviour.
    """
    base_power = move.get("basePower", 0)
    if not base_power:
        return int(bP_none_moves(move))
    move_type = move.get("type", "Normal")
    return int(calc_atk_dmg(level, multiplier, base_power, atk_stat, def_stat,
                             attacker_type, move_type, defender_type, critRatio))


# ---------------------------------------------------------------------------
# Turn resolution (Study Battle / Command Battle)
#
# Everything below is pure: it takes Pokemon-like objects (anything with
# name, level, type, stats, hp, max_hp, battle_status, attacks), a random
# source and an optional translate function, and returns a TurnResult.
# ``on_review_card`` in ``__init__.py`` owns the UI side (tooltips, sounds,
# raids, trainer sync).
# ---------------------------------------------------------------------------

NO_STATUS = (None, "", "fighting", "Fighting", "none", "None")

# Gen 3 status immunities by type.
STATUS_IMMUNE_TYPES = {
    "brn": {"Fire"},
    "psn": {"Poison", "Steel"},
    "tox": {"Poison", "Steel"},
    "frz": {"Ice"},
}

FOCUS_FOR_CRIT = 3     # correct answers in a row for a guaranteed critical hit
FOCUS_FOR_DOUBLE = 6   # correct answers in a row to act twice in one turn
DODGE_CHANCE = 0.5     # chance to dodge the enemy's attack after a correct round
STAT_STAGE_CAP = 4.0   # in-battle stat changes stay within 1/4x .. 4x

FALLBACK_MOVE = {
    "name": "Struggle", "basePower": 50, "type": "Normal", "category": "Physical",
    "accuracy": True, "target": "normal", "priority": 0,
}


def _t(translate, key, default, **kwargs):
    """Translate ``key`` if a translator was given, else format ``default``."""
    if translate is not None:
        try:
            text = translate(key, **kwargs)
            if text and text != key:
                return text
        except (KeyError, IndexError, ValueError, TypeError):
            # A translation with a missing placeholder must not break a turn.
            pass
    return default.format(**kwargs)


def has_status(pokemon):
    return getattr(pokemon, "battle_status", None) not in NO_STATUS


def _types(pokemon):
    t = getattr(pokemon, "type", None) or ["Normal"]
    if isinstance(t, str):
        t = [t]
    return [x.capitalize() for x in t]


def battle_stat(pokemon, key):
    """Current in-battle value of a stat (includes stat-stage changes)."""
    battle_stats = getattr(pokemon, "_battle_stats", None) or {}
    value = battle_stats.get(key)
    if value is None:
        value = (getattr(pokemon, "stats", None) or {}).get(key, 1)
    return max(1, value or 1)


def change_stat_stage(pokemon, key, stage):
    """Apply a stat-stage change to the in-battle copy of the stats only.

    The old code multiplied ``pokemon.stats`` directly, so a few Swords
    Dances permanently inflated the Pokemon's real stats.
    """
    base = (getattr(pokemon, "stats", None) or {}).get(key, 1) or 1
    battle_stats = getattr(pokemon, "_battle_stats", None)
    if battle_stats is None:
        battle_stats = {}
        pokemon._battle_stats = battle_stats
    current = battle_stats.get(key, base) or base
    factor = get_multiplier_stats(max(-6, min(6, stage)))
    new_value = current * factor
    new_value = max(base / STAT_STAGE_CAP, min(base * STAT_STAGE_CAP, new_value))
    battle_stats[key] = new_value
    return new_value


def effective_speed(pokemon):
    speed = battle_stat(pokemon, "spe")
    if getattr(pokemon, "battle_status", None) == "par":
        speed *= 0.25  # Gen 3: paralysis quarters Speed
    return speed


def move_hits(move, rng=random):
    """Roll accuracy. ``accuracy: True`` never misses; 70 means a 70% chance.

    The old check compared ``random() > 100 / acc`` which is never true for
    acc <= 100, so no move could ever miss.
    """
    acc = move.get("accuracy", True)
    if acc is True or acc is None:
        return True
    try:
        acc = float(acc)
    except (TypeError, ValueError):
        return True
    return rng.random() * 100 < acc


def try_inflict_status(target, status, rng=random):
    """Give ``target`` a major status if it has none and isn't immune.

    Returns True if the status was applied.
    """
    if status in NO_STATUS or has_status(target):
        return False
    immune = STATUS_IMMUNE_TYPES.get(status, set())
    if immune & set(_types(target)):
        return False
    target.battle_status = status
    if status == "slp":
        target.slp_counter = rng.randint(2, 4)
    if status == "tox":
        target.tox_counter = 0
    return True


STATUS_NAMES = {
    "brn": "burned", "psn": "poisoned", "tox": "badly poisoned",
    "par": "paralyzed", "slp": "asleep", "frz": "frozen solid",
}


def before_move(actor, move, rng=random, translate=None):
    """Sleep / freeze / paralysis checks for the Pokemon about to move.

    Returns (can_act, message).
    """
    status = getattr(actor, "battle_status", None)
    name = actor.name.capitalize()
    if status == "slp":
        turns = getattr(actor, "slp_counter", 0) or 0
        if turns > 0:
            actor.slp_counter = turns - 1
            return False, _t(translate, "pokemon_asleep", "{pokemon_name} is fast asleep.", pokemon_name=name)
        actor.battle_status = "fighting"
        return True, f"{name} woke up!"
    if status == "frz":
        thaws = rng.random() < 0.2 or (move.get("type", "").capitalize() == "Fire" and move.get("target") != "self")
        if thaws:
            actor.battle_status = "fighting"
            return True, f"{name} thawed out!"
        return False, f"{name} is frozen solid!"
    if status == "par" and rng.random() < 0.25:
        return False, _t(translate, "pokemon_is_paralyzed", "{pokemon_name} is paralyzed! It can't move!", pokemon_name=name)
    return True, ""


def end_of_turn(pokemon):
    """Burn / poison damage at the end of the turn. Returns a message or ''."""
    status = getattr(pokemon, "battle_status", None)
    if pokemon.hp <= 0 or status not in ("brn", "psn", "tox"):
        return ""
    max_hp = max(1, getattr(pokemon, "max_hp", 1) or 1)
    if status == "tox":
        pokemon.tox_counter = (getattr(pokemon, "tox_counter", 0) or 0) + 1
        dmg = max(1, max_hp * pokemon.tox_counter // 16)
    else:
        dmg = max(1, max_hp // 8)  # Gen 3: burn and poison both take 1/8
    pokemon.hp = max(0, int(pokemon.hp - dmg))
    verb = "its burn" if status == "brn" else "poison"
    return f"{pokemon.name.capitalize()} is hurt by {verb}! (-{dmg})"


@dataclass
class AttackOutcome:
    move_name: str = ""
    move: dict = field(default_factory=dict)
    damage: int = 0
    acted: bool = False
    hit: bool = False
    critical_forced: bool = False
    effectiveness: float = 1.0
    atk_stat: float = 0
    def_stat: float = 0
    messages: list = field(default_factory=list)


def _lookup_move(move_name, find_move):
    try:
        move = find_move(move_name) if move_name else None
    except Exception:  # noqa: BLE001 - bad move data falls back to Struggle
        move = None
    return dict(move) if move else dict(FALLBACK_MOVE)


def resolve_attack(attacker, defender, move_name, rng=random, translate=None,
                   force_miss=False, force_crit=False, find_move=None):
    """One Pokemon uses one move on the other. Mutates HP, stats and status."""
    find_move = find_move or find_details_move
    move = _lookup_move(move_name, find_move)
    out = AttackOutcome(move_name=move.get("name", move_name or "Struggle"), move=move)
    a_name, d_name = attacker.name.capitalize(), defender.name.capitalize()

    can_act, msg = before_move(attacker, move, rng, translate)
    if msg:
        out.messages.append(msg)
    if not can_act:
        return out
    out.acted = True
    out.messages.append(_t(translate, "pokemon_chose_attack", "{pokemon_name} used {pokemon_attack}!",
                           pokemon_name=a_name, pokemon_attack=out.move_name))

    if force_miss or not move_hits(move, rng):
        out.messages.append(_t(translate, "move_has_missed", "The attack missed!"))
        return out
    out.hit = True

    category = move.get("category", "Physical")
    if category == "Status":
        boosts = move.get("boosts") or {}
        target_self = move.get("target") in ("self", "allySide", "adjacentAllyOrSelf")
        who = attacker if target_self else defender
        for stat, stage in boosts.items():
            change_stat_stage(who, stat, stage)
            word = "rose" if stage > 0 else "fell"
            out.messages.append(f"{who.name.capitalize()}'s {stat.upper()} {word}!")
        status = move.get("status")
        if status and not target_self:
            if try_inflict_status(defender, status, rng):
                out.messages.append(f"{d_name} is {STATUS_NAMES.get(status, status)}!")
            else:
                out.messages.append("But it failed!")
        return out

    # Damaging move.
    if category == "Special":
        atk, dfn = battle_stat(attacker, "spa"), battle_stat(defender, "spd")
    else:
        atk, dfn = battle_stat(attacker, "atk"), battle_stat(defender, "def")
        if getattr(attacker, "battle_status", None) == "brn":
            atk *= 0.5  # Gen 3: burn halves physical damage
    out.atk_stat, out.def_stat = atk, dfn

    move_type = move.get("type", "Normal")
    eff = get_effectiveness(move_type, _types(defender))
    out.effectiveness = 1.0 if eff is None else eff
    if out.effectiveness == 0:
        out.messages.append(f"It doesn't affect {d_name}...")
        return out

    crit_ratio = 4 if force_crit else move.get("critRatio", 1)
    if move.get("basePower", 0):
        dmg = int(calc_atk_dmg(attacker.level, 1, move["basePower"], atk, dfn,
                               _types(attacker), move_type, _types(defender), crit_ratio))
        dmg = max(1, dmg)
    else:
        dmg = int(bP_none_moves(move))
    out.critical_forced = force_crit
    out.damage = dmg
    defender.hp = max(0, int(defender.hp - dmg))
    if force_crit:
        out.messages.append("Focus! A critical hit!")
    if out.effectiveness > 1:
        out.messages.append("It's super effective!")
    elif out.effectiveness < 1:
        out.messages.append("It's not very effective...")
    out.messages.append(_t(translate, "dmg_dealt", "{pokemon_name} took {dmg} damage.",
                           dmg=dmg, pokemon_name=d_name))

    secondary = move.get("secondary") or {}
    sec_status = secondary.get("status")
    chance = (secondary.get("chance", 0) or 0) / 100
    if (sec_status and defender.hp > 0 and rng.random() < chance
            and try_inflict_status(defender, sec_status, rng)):
        out.messages.append(f"{d_name} is {STATUS_NAMES.get(sec_status, sec_status)}!")
    return out


@dataclass
class TurnResult:
    player_attacks: list = field(default_factory=list)   # AttackOutcome per player action
    enemy_attack: object = None                          # AttackOutcome or None
    sequence: list = field(default_factory=list)         # [("player"|"enemy"|"dodge", AttackOutcome|None)] in order
    dodged: bool = False
    focus_used: int = 0
    acted_twice: bool = False
    enemy_fainted: bool = False
    player_fainted: bool = False
    messages: list = field(default_factory=list)

    @property
    def player_damage(self):
        return sum(a.damage for a in self.player_attacks)

    @property
    def enemy_damage(self):
        return self.enemy_attack.damage if self.enemy_attack else 0

    @property
    def text(self):
        return "\n".join(m for m in self.messages if m)


def _priority(move_name, find_move):
    return _lookup_move(move_name, find_move).get("priority", 0) or 0


def resolve_turn(player, enemy, player_move, enemy_move, correct, focus=0,
                 rng=random, translate=None, find_move=None, enemy_attacks=True):
    """Resolve one battle turn driven by a flashcard answer.

    * ``correct`` - the round had no "Again". A wrong round makes the
      player's move miss and the enemy's attack can't be dodged.
    * ``focus`` - correct answers in a row. At FOCUS_FOR_CRIT the player's
      hit is a guaranteed critical; at FOCUS_FOR_DOUBLE it also acts twice.
      ``TurnResult.focus_used`` says how much focus the caller should spend.
    * Turn order follows move priority, then Speed (ties go to the player).
    """
    find_move = find_move or find_details_move
    result = TurnResult()
    force_crit = correct and focus >= FOCUS_FOR_CRIT
    act_twice = correct and focus >= FOCUS_FOR_DOUBLE
    if act_twice:
        result.focus_used = focus
    elif force_crit:
        result.focus_used = FOCUS_FOR_CRIT

    def player_action(crit):
        out = resolve_attack(player, enemy, player_move, rng, translate,
                             force_miss=not correct, force_crit=crit, find_move=find_move)
        if not correct and out.acted:
            out.messages.insert(1, f"{player.name.capitalize()} lost focus...")
        result.player_attacks.append(out)
        result.sequence.append(("player", out))
        result.messages.extend(out.messages)

    def enemy_action():
        if not enemy_attacks:
            return
        if correct and rng.random() < DODGE_CHANCE:
            result.dodged = True
            result.sequence.append(("dodge", None))
            result.messages.append(f"{player.name.capitalize()} dodged {enemy.name.capitalize()}'s attack!")
            return
        out = resolve_attack(enemy, player, enemy_move, rng, translate, find_move=find_move)
        result.enemy_attack = out
        result.sequence.append(("enemy", out))
        result.messages.extend(out.messages)

    p_key = (_priority(player_move, find_move), effective_speed(player))
    e_key = (_priority(enemy_move, find_move), effective_speed(enemy))
    order = [player_action, enemy_action] if p_key >= e_key else [enemy_action, player_action]

    for action in order:
        if player.hp <= 0 or enemy.hp <= 0:
            break
        if action is player_action:
            player_action(force_crit)
        else:
            enemy_action()

    if act_twice and player.hp > 0 and enemy.hp > 0:
        result.acted_twice = True
        result.messages.append(f"{player.name.capitalize()} is in the zone and moves again!")
        player_action(False)

    for mon in (player, enemy):
        msg = end_of_turn(mon)
        if msg:
            result.messages.append(msg)

    result.enemy_fainted = enemy.hp <= 0
    result.player_fainted = player.hp <= 0
    if result.enemy_fainted:
        result.messages.append(_t(translate, "pokemon_fainted", "{enemy_pokemon_name} fainted!",
                                  enemy_pokemon_name=enemy.name.capitalize()))
    return result


BATTLE_MODES = ("study", "command")


def get_battle_mode(settings):
    """'study' (automatic) or 'command' (player picks moves).

    Falls back to the older ``controls.allow_to_choose_moves`` switch for
    configs written before ``battle.mode`` existed.
    """
    mode = str(settings.get("battle.mode", "") or "").lower()
    if mode in BATTLE_MODES:
        return mode
    return "command" if settings.get("controls.allow_to_choose_moves", False) else "study"


def reset_for_new_encounter(pokemon):
    """Clear in-battle stat changes and status when a new battle starts."""
    if hasattr(pokemon, "_update_battle_stats"):
        pokemon._update_battle_stats()
    else:
        pokemon._battle_stats = dict(getattr(pokemon, "stats", {}) or {})
    pokemon.battle_status = "fighting"
    pokemon.slp_counter = 0
    pokemon.tox_counter = 0
