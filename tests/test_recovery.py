import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "recovery", Path(__file__).parent.parent / "src" / "Ankimon" / "functions" / "recovery.py")
recovery = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(recovery)


def mons(n):
    return [{"individual_id": f"p{i}", "level": i} for i in range(n)]


def test_only_pokemon_gets_straight_back_up():
    resting = {}
    assert recovery.faint(resting, "p0", mons(1), []) == ("alone", None)
    assert resting == {}


def test_next_healthy_one_steps_in_team_first():
    resting = {}
    kind, p = recovery.faint(resting, "p0", mons(4), ["p0", "p1"])
    assert (kind, p["individual_id"]) == ("switch", "p1")
    assert resting == {"p0": recovery.REST_CARDS}


def test_resting_recovers_after_enough_cards():
    resting = {"p0": 2}
    assert recovery.tick(resting) == []
    assert recovery.tick(resting) == ["p0"]
    assert resting == {}


def test_everyone_down_revives_the_closest():
    resting = {"p1": 3, "p2": 12}
    kind, p = recovery.faint(resting, "p0", mons(3), [])
    assert (kind, p["individual_id"]) == ("wiped", "p1")
    assert "p1" not in resting and resting["p0"] == recovery.REST_CARDS


def test_trainer_fight_is_limited_to_party_of_six():
    collection = mons(9)  # party by level: p8..p3
    resting = {f"p{i}": 5 for i in range(3, 8)}
    kind, _ = recovery.faint(resting, "p8", collection, [], trainer_fight=True)
    assert kind == "wiped"
    resting = {f"p{i}": 5 for i in range(3, 8)}
    kind, p = recovery.faint(resting, "p8", collection, [])
    assert kind == "switch" and p["individual_id"] in {"p0", "p1", "p2"}


def test_items_shorten_the_wait():
    resting = {"p0": 20}
    assert recovery.use_item(resting, "p0", "wiki-berry") and resting["p0"] == 10
    assert not recovery.use_item(resting, "p0", "everstone") and resting["p0"] == 10
    assert recovery.use_item(resting, "p0", "potion") and resting == {}
    resting = {"p0": 20}
    assert recovery.use_item(resting, "p0", "revive") and resting == {}
    assert not recovery.use_item(resting, "p0", "revive")


def test_load_survives_a_missing_or_broken_file(tmp_path):
    assert recovery.load(tmp_path / "nope.json") == {}
    (tmp_path / "bad.json").write_text("[1]")
    assert recovery.load(tmp_path / "bad.json") == {}
    recovery.save(tmp_path / "ok.json", {"p0": 4})
    assert recovery.load(tmp_path / "ok.json") == {"p0": 4}
