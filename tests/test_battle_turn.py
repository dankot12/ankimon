"""Tests for the flashcard-driven battle turn (Study / Command Battle)."""
import random

import pytest

from Ankimon.functions import battle_engine as be
from Ankimon.pyobj.pokemon_obj import PokemonObject

MOVES = {
    "tackle": {"name": "Tackle", "basePower": 40, "type": "Normal", "category": "Physical",
               "accuracy": 100, "target": "normal", "priority": 0},
    "surf": {"name": "Surf", "basePower": 90, "type": "Water", "category": "Special",
             "accuracy": 100, "target": "normal", "priority": 0},
    "hypnosis": {"name": "Hypnosis", "basePower": 0, "type": "Psychic", "category": "Status",
                 "accuracy": 60, "target": "normal", "status": "slp", "priority": 0},
    "thunderwave": {"name": "Thunder Wave", "basePower": 0, "type": "Electric", "category": "Status",
                    "accuracy": 100, "target": "normal", "status": "par", "priority": 0},
    "swordsdance": {"name": "Swords Dance", "basePower": 0, "type": "Normal", "category": "Status",
                    "accuracy": True, "target": "self", "boosts": {"atk": 2}, "priority": 0},
    "quickattack": {"name": "Quick Attack", "basePower": 40, "type": "Normal", "category": "Physical",
                    "accuracy": 100, "target": "normal", "priority": 1},
    "willowisp": {"name": "Will-O-Wisp", "basePower": 0, "type": "Fire", "category": "Status",
                  "accuracy": 100, "target": "normal", "status": "brn", "priority": 0},
}


def find_move(name):
    return MOVES.get(name)


def mon(name="Mudkip", types=("Water",), level=20, spe=40, **stats):
    base = {"hp": 50, "atk": 70, "def": 50, "spa": 50, "spd": 50, "spe": spe}
    base.update(stats)
    p = PokemonObject(name=name, type=list(types), level=level, stats=base, attacks=["tackle"],
                      battle_status="fighting")
    return p


class FixedRng:
    """random() always returns ``value``; randint returns the low end."""
    def __init__(self, value):
        self.value = value

    def random(self):
        return self.value

    def randint(self, a, b):
        return a


def test_move_hits_respects_accuracy():
    assert be.move_hits({"accuracy": 70}, FixedRng(0.69))
    assert not be.move_hits({"accuracy": 70}, FixedRng(0.71))
    assert be.move_hits({"accuracy": True}, FixedRng(0.99))


def test_correct_round_hits_and_wrong_round_misses():
    random.seed(1)
    p, e = mon(), mon("Zigzagoon", ("Normal",), spe=10)
    hp = e.hp
    be.resolve_turn(p, e, "tackle", "tackle", correct=True, find_move=find_move, enemy_attacks=False)
    assert e.hp < hp

    e2 = mon("Zigzagoon", ("Normal",), spe=10)
    hp2 = e2.hp
    r = be.resolve_turn(p, e2, "tackle", "tackle", correct=False, find_move=find_move, enemy_attacks=False)
    assert e2.hp == hp2
    assert r.player_damage == 0


def test_wrong_round_means_enemy_always_attacks():
    p, e = mon(spe=100), mon("Poochyena", ("Dark",), spe=10)
    r = be.resolve_turn(p, e, "tackle", "tackle", correct=False, rng=FixedRng(0.0), find_move=find_move)
    assert not r.dodged
    assert r.enemy_damage > 0


def test_correct_round_can_dodge():
    p, e = mon(), mon("Poochyena", ("Dark",))
    hp = p.hp
    r = be.resolve_turn(p, e, "tackle", "tackle", correct=True, rng=FixedRng(0.1), find_move=find_move)
    assert r.dodged
    assert p.hp == hp


def test_focus_three_gives_guaranteed_crit_and_is_spent():
    p, e = mon(), mon("Zigzagoon", ("Normal",), hp=200, spe=10)
    r = be.resolve_turn(p, e, "tackle", "tackle", correct=True, focus=3,
                        find_move=find_move, enemy_attacks=False)
    assert r.player_attacks[0].critical_forced
    assert r.focus_used == 3
    assert not r.acted_twice


def test_focus_six_acts_twice():
    p, e = mon(), mon("Zigzagoon", ("Normal",), hp=255, spe=10)
    r = be.resolve_turn(p, e, "tackle", "tackle", correct=True, focus=6,
                        find_move=find_move, enemy_attacks=False)
    assert r.acted_twice
    assert len(r.player_attacks) == 2
    assert r.focus_used == 6


def test_faster_pokemon_moves_first():
    p, e = mon(spe=10), mon("Zigzagoon", ("Normal",), spe=100)
    r = be.resolve_turn(p, e, "tackle", "tackle", correct=False, rng=FixedRng(0.0), find_move=find_move)
    assert r.messages[0].startswith("Zigzagoon")


def test_priority_beats_speed():
    p, e = mon(spe=10), mon("Zigzagoon", ("Normal",), spe=100)
    r = be.resolve_turn(p, e, "quickattack", "tackle", correct=True, rng=FixedRng(0.9), find_move=find_move)
    assert r.messages[0].startswith("Mudkip")


def test_enemy_status_move_lands_on_player_not_enemy():
    p, e = mon(), mon("Ralts", ("Psychic",))
    be.resolve_attack(e, p, "thunderwave", FixedRng(0.0), find_move=find_move)
    assert p.battle_status == "par"
    assert e.battle_status == "fighting"


def test_status_immunity_by_type():
    torchic = mon("Torchic", ("Fire",))
    assert not be.try_inflict_status(torchic, "brn")
    assert be.try_inflict_status(mon(), "brn")


def test_sleep_blocks_moves_then_wakes():
    p = mon()
    p.battle_status, p.slp_counter = "slp", 1
    can_act, _ = be.before_move(p, MOVES["tackle"], FixedRng(0.9))
    assert not can_act
    can_act, msg = be.before_move(p, MOVES["tackle"], FixedRng(0.9))
    assert can_act and "woke" in msg


def test_burn_and_poison_deal_one_eighth():
    p = mon()
    p.battle_status = "brn"
    hp = p.hp
    be.end_of_turn(p)
    assert hp - p.hp == max(1, p.max_hp // 8)


def test_stat_boosts_do_not_touch_real_stats():
    p = mon()
    real_atk = p.stats["atk"]
    for _ in range(5):
        be.resolve_attack(p, mon("Wurmple", ("Bug",)), "swordsdance", FixedRng(0.0), find_move=find_move)
    assert p.stats["atk"] == real_atk
    assert p._battle_stats["atk"] == pytest.approx(real_atk * be.STAT_STAGE_CAP)
    be.reset_for_new_encounter(p)
    assert p._battle_stats["atk"] == real_atk


def test_type_immunity_deals_no_damage():
    gastly = mon("Gastly", ("Ghost", "Poison"))
    out = be.resolve_attack(mon(), gastly, "tackle", FixedRng(0.0), find_move=find_move)
    assert out.damage == 0
    assert gastly.hp == gastly.max_hp


def test_unknown_move_falls_back_to_struggle():
    out = be.resolve_attack(mon(), mon("Zigzagoon", ("Normal",)), "notamove", FixedRng(0.0), find_move=find_move)
    assert out.move_name == "Struggle"
    assert out.damage > 0


class DictSettings(dict):
    def get(self, key, default=None):
        return super().get(key, default)


@pytest.mark.parametrize("cfg,expected", [
    ({"battle.mode": "command"}, "command"),
    ({"battle.mode": "study"}, "study"),
    ({"controls.allow_to_choose_moves": True}, "command"),
    ({}, "study"),
])
def test_battle_mode(cfg, expected):
    assert be.get_battle_mode(DictSettings(cfg)) == expected


def test_sequence_records_action_order_for_animation():
    """The animation replays turn.sequence, so it must list who acted, in order."""
    fast, slow = mon("Fast", ("Normal",), spe=200), mon("Slow", ("Normal",), spe=1)
    r = be.resolve_turn(fast, slow, "tackle", "tackle", correct=False, rng=FixedRng(0.99),
                        find_move=find_move)
    assert [kind for kind, _ in r.sequence][:1] == ["player"]

    r = be.resolve_turn(slow, fast, "tackle", "tackle", correct=False, rng=FixedRng(0.99),
                        find_move=find_move)
    assert r.sequence[0][0] == "enemy"          # faster enemy goes first
    assert all(out is None or hasattr(out, "move_name") for _, out in r.sequence)

    tank = mon("Tank", ("Normal",), spe=1, hp=999, **{"def": 999})
    r = be.resolve_turn(fast, tank, "tackle", "tackle", correct=True, rng=FixedRng(0.0),
                        find_move=find_move)
    assert ("dodge", None) in r.sequence        # a correct round with a low roll dodges
