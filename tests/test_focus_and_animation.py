"""Streak criticals, double attacks and the battle animation frames."""
from types import SimpleNamespace

from Ankimon.functions import focus as f


def result(damage, enemy_hp=100, user_hp=50):
    state = SimpleNamespace(
        opponent=SimpleNamespace(active=SimpleNamespace(hp=enemy_hp - damage)),
        user=SimpleNamespace(active=SimpleNamespace(hp=user_hp)),
    )
    instructions = [["damage", "opponent", damage]] if damage else []
    return ({"instructions": instructions}, state, 0, damage, 0, None)


def charged(cards):
    focus = f.Focus()
    for _ in range(cards):
        focus.record("good")
    return focus


def never(state, reset):
    raise AssertionError("no second attack expected")


def test_no_bonus_before_three_correct_answers():
    focus = charged(2)
    out, hits = f.apply(focus, result(20), never)
    assert hits == [{"damage": 20, "critical": False}]
    assert out[1].opponent.active.hp == 80


def test_three_in_a_row_is_a_critical_hit():
    focus = charged(3)
    out, hits = f.apply(focus, result(20), never)
    assert hits == [{"damage": 30, "critical": True}]
    assert out[1].opponent.active.hp == 70
    assert f.damage_to(out[0]["instructions"], "opponent") == 30
    assert not focus.crit_ready and focus.double_charge == 3


def test_again_resets_the_streak():
    focus = charged(5)
    focus.record("again")
    assert not focus.crit_ready and focus.double_charge == 0


def test_six_in_a_row_attacks_twice_even_after_criticals():
    focus = f.Focus()
    doubles = 0
    for _ in range(3):            # three rounds of two cards, as by default
        focus.record("good")
        focus.record("good")

        def again(state, reset):
            state.opponent.active.hp -= 7
            return ({"instructions": [["damage", "opponent", 7]]}, state, 0, 7, reset, None)

        _, hits = f.apply(focus, result(20), again)
        doubles += len(hits) == 2
    assert doubles == 1 and focus.double_charge == 0


def test_a_missed_attack_keeps_the_charge():
    focus = charged(3)
    f.apply(focus, result(0), never)
    assert focus.crit_ready


def test_critical_never_takes_hp_below_zero():
    out, hits = f.apply(charged(3), result(20, enemy_hp=22), never)
    assert out[1].opponent.active.hp == 0 and hits[0]["damage"] == 22


def test_no_second_attack_on_a_fainted_enemy():
    focus = charged(6)
    _, hits = f.apply(focus, result(20, enemy_hp=20), never)
    assert len(hits) == 1 and focus.double_ready  # saved for the next one


def turn(actions, hp=(40, 40), final=(40, 10)):
    return {
        "player": "Gligar", "enemy": "Machop",
        "hp": {"player": hp[0], "enemy": hp[1]},
        "final_hp": {"player": final[0], "enemy": final[1]},
        "actions": actions,
    }


def hit(who="player", damage=30, **extra):
    action = {"who": who, "move": "Poison Sting", "type": "Poison", "category": "Physical",
              "damage": damage, "critical": False, "effectiveness": 1, "second": False}
    action.update(extra)
    return action


def frames_for(t):
    from Ankimon.pyobj.battle_animation import build_frames

    return build_frames(t)


def test_animation_lunges_drains_hp_and_ends_on_the_real_hp():
    frames = frames_for(turn([hit(critical=True)]))
    assert any(fr.get("player_dx", 0) > 0 for fr in frames)
    assert any(fr.get("fx", {}).get("target") == "enemy" for fr in frames)
    assert any(fr.get("sound") == "HurtSuper" for fr in frames)
    assert any(fr["text"] == "A critical hit!" for fr in frames)
    hps = [fr["hp"]["enemy"] for fr in frames]
    assert hps[0] == 40 and hps[-1] == 10 and hps == sorted(hps, reverse=True)


def test_animation_shows_the_second_attack_and_the_faint():
    frames = frames_for(turn([hit(damage=20), hit(damage=20, second=True)], final=(40, 0)))
    assert any("moves again" in fr["text"] for fr in frames)
    assert any(fr["text"] == "Machop fainted!" for fr in frames)
    assert frames[-1]["hp"]["enemy"] == 0


def test_a_fainted_pokemon_does_not_attack():
    frames = frames_for(turn([hit(damage=40), hit("enemy", damage=5)], final=(40, 0)))
    assert not any(fr["text"].startswith("Machop used") for fr in frames)
