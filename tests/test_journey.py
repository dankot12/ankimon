"""Tests for the gym journey (functions/journey.py)."""
from Ankimon.functions import journey as j


def test_stage_data_is_sane():
    ids = [s["id"] for s in j.STAGES]
    assert len(ids) == len(set(ids))
    assert sum(1 for s in j.STAGES if s["kind"] == "gym") == 8
    assert j.STAGES[-1]["kind"] == "champion"
    for s in j.STAGES:
        assert s["team"] and s["intro"] and s["win"] and s["lose"]


def test_effective_level_scales_to_player():
    assert j.effective_level(15, 5, 0) == 5       # first fight: an even match
    assert j.effective_level(15, 5, 3) == 8       # the gap grows by one per stage
    assert j.effective_level(15, 50, 1) == 15     # never above the trainer's real level
    assert j.effective_level(9, 1, 0) == 2        # floor


def test_rival_counters_your_starter():
    assert j.rival_line_for(["Grass"]) == "fire"
    assert j.rival_line_for(["Fire"]) == "water"
    assert j.rival_line_for(["Water", "Ground"]) == "grass"
    assert j.rival_line_for(["Normal"]) == "water"


def test_full_gym_win_gives_badge_and_unlocks_next():
    st = j.default_state()
    j.start_fight(st, 10, ["Grass"])               # stage 0 is the rival
    assert j.current_member(st)["species"] == "torchic"  # fire line counters grass
    assert j.advance(st)[0] == "next"
    kind, stage = j.advance(st)
    assert kind == "won" and stage["id"] == "rival1"
    assert st["stage"] == 1 and st["badges"] == [] and st["fight"] is None

    j.start_fight(st, 10, ["Grass"])               # Roxanne
    assert j.current_stage(st)["id"] == "roxanne"
    j.advance(st)
    kind, stage = j.advance(st)
    assert st["badges"] == ["Stone Badge"] and st["stage"] == 2


def test_losing_keeps_the_stage_open():
    st = j.default_state()
    j.start_fight(st, 10, ["Water"])
    j.advance(st)
    j.lose(st)
    assert st["fight"] is None and st["stage"] == 0


def test_each_rival_is_a_distinct_named_character():
    rivals = [x for x in j.STAGES if x["kind"] == "rival"]
    assert len(rivals) == 3
    assert len({r["name"] for r in rivals}) == 3          # unique names
    assert len({r["intro"] for r in rivals}) == 3          # unique dialogue
    for r in rivals:
        assert r["name"] in r["intro"] and r["name"] in r["win"] and r["name"] in r["lose"]


def test_every_stage_has_story_text():
    for st in j.STAGES:
        assert len(st["last"]) <= 32, st["id"]               # fits the message box
        assert len(st["intro"]) > 150 and len(st["win"]) > 80 and len(st["lose"]) > 60, st["id"]
        if st["id"] != "champion":
            assert st["teaser"], st["id"]                    # every win sets up the next fight
    assert j.PROLOGUE


def test_only_the_first_rival_follows_your_starter():
    st = j.default_state()
    st["rival_line"] = "water"
    j.start_fight(st, 60, [])
    assert j.current_member(st)["species"] == "mudkip"
    st["stage"] = [x["id"] for x in j.STAGES].index("rival3")
    j.start_fight(st, 60, [])
    assert j.current_member(st)["species"] == "flygon"


def test_state_roundtrip_and_summary(tmp_path):
    st = j.default_state()
    st["badges"] = ["Stone Badge", "Champion"]
    path = tmp_path / "sub" / "journey.json"
    j.save_state(str(path), st)
    assert j.load_state(str(path))["badges"] == ["Stone Badge", "Champion"]
    assert j.load_state(str(tmp_path / "missing.json")) == j.default_state()
    assert j.summary(st)["badges"] == 1
    assert j.summary(st)["total_badges"] == 8


def test_journey_never_ends_and_each_tour_is_harder():
    st = j.default_state()
    levels = []
    for tour in range(3):
        for _ in j.STAGES:
            fight = j.start_fight(st, 20, ["Fire"])
            if _["id"] == "roxanne":
                levels.append(fight["team"][0]["level"])
            kind = None
            while kind not in ("won", "cycle"):
                kind, _stage = j.advance(st)
            st["wild_seen"] = st["wild_needed"]       # skip the wild gap
        assert st["tour"] == tour + 1 and st["stage"] == 0 and kind == "cycle"
    assert not j.is_complete(st) and j.current_stage(st)["id"] == "rival1"
    assert levels[0] < levels[1] < levels[2]           # trainers get stronger every tour
    assert "Champion" in st["badges"] and st["badges"].count("Champion") == 1


def test_tour_levels_are_capped():
    assert j.effective_level(57, 100, 16, tour=50) == j.MAX_LEVEL
    assert j.effective_level(10, 5, 0, tour=2) == 11   # base 20, capped by player + slack
    assert j.summary(j.default_state())["tour"] == 1


class _Rng:
    def __init__(self, n):
        self.n = n

    def randint(self, a, b):
        return self.n


def test_wild_encounters_gate_the_next_story_fight():
    st = j.default_state()
    assert j.ready(st)                          # the very first fight is open
    j.start_fight(st, 10, ["Grass"])
    while j.advance(st, rng=_Rng(4))[0] == "next":
        pass
    assert st["wild_needed"] == 4 and not j.ready(st)
    for i in range(3):
        assert j.note_wild_defeated(st) is False
    assert j.wild_remaining(st) == 1
    assert j.note_wild_defeated(st) is True     # the 4th makes the trainer ready
    assert j.ready(st)
    assert j.note_wild_defeated(st) is False    # no overcounting


def test_wild_gap_is_random_within_bounds():
    for _ in range(50):
        st = j.default_state()
        j.start_fight(st, 10, [])
        while j.advance(st)[0] == "next":
            pass
        assert j.WILD_GAP[0] <= st["wild_needed"] <= j.WILD_GAP[1]


def test_wild_defeats_during_a_fight_do_not_count():
    st = j.default_state()
    st["wild_needed"] = 3
    j.start_fight(st, 10, [])
    assert j.note_wild_defeated(st) is False and st["wild_seen"] == 0


def test_every_journey_badge_has_an_achievement_id_sprite_and_text():
    import json, pathlib
    root = pathlib.Path(__file__).resolve().parent.parent / "src" / "Ankimon"
    texts = json.loads((root / "addon_files" / "badges.json").read_text(encoding="utf-8"))
    badge_names = {s["badge"] for s in j.STAGES if s["badge"]}
    assert badge_names == set(j.BADGE_IDS)
    assert len(set(j.BADGE_IDS.values())) == len(j.BADGE_IDS)
    for name, n in j.BADGE_IDS.items():
        assert n > 67                                         # never collides with the original achievements
        assert str(n) in texts and texts[str(n)] != "Add"
        assert (root / "user_files" / "sprites" / "badges" / f"{n}.png").exists()


def test_tour_story_arcs_cover_every_stage_kind_and_repeat_forever():
    assert j.tour_arc(0) is None
    kinds = {s["kind"] for s in j.STAGES}
    assert kinds == {"rival", "gym", "elite", "champion"}
    for arc in j.ARCS:
        assert arc["title"] and len(arc["premise"]) > 150
        for kind in ("rival", "gym", "elite", "champion"):
            assert len(arc["lines"][kind]) > 40
    assert len({a["title"] for a in j.ARCS}) == len(j.ARCS)
    n = len(j.ARCS)
    assert j.tour_arc(1) is j.ARCS[0] and j.tour_arc(n) is j.ARCS[-1]
    assert j.tour_arc(n + 1) is j.ARCS[0]                    # and round again, never running out
    assert j.tour_arc(10_000) is not None


def test_tour_line_prefers_stage_id_over_kind():
    kai = j.STAGE_BY_ID["rival1"]
    assert j.tour_line(1, kai, {"r1": "Kai", "r2": "Mira", "r3": "Dax"}).startswith("Kai:")   # speaker is the cast rival
    assert j.tour_line(1, dict(kai, name="Pip"), {"r1": "Pip", "r2": "x", "r3": "y"}).startswith("Pip:")
    roxanne = j.STAGE_BY_ID["roxanne"]
    assert j.tour_line(1, roxanne) == j.ARCS[0]["lines"]["gym"]
    assert j.tour_line(0, kai) == ""


def test_cast_has_20_to_25_rivals_with_valid_data():
    import json, pathlib
    from Ankimon.functions import journey_cast as c
    assert 20 <= len(c.RIVALS) + 3 <= 25 + 3
    dex = json.loads((pathlib.Path(j.__file__).resolve().parent.parent / "user_files" / "data_files" / "pokedex.json").read_text())
    keys = [x["key"] for x in c.RIVALS + c.TRAINERS]
    assert len(keys) == len(set(keys))
    for x in c.RIVALS + c.TRAINERS:
        assert x["name"] and x["intro"] and x["win"] and x["lose"] and x["teaser"]
        assert len(x["last"]) <= 32, x["key"]
        assert all(sp in dex for sp in x["team"]), x["key"]


def _clear_tour(st):
    st["wild_seen"] = st["wild_needed"]


def test_rivals_are_recast_each_tour_and_rotate_through_everyone():
    import random
    st = j.default_state()
    st["tour"] = 1
    rng = random.Random(3)
    seen_rivals = set()
    returning_seen = False
    for tour in range(1, 12):
        st["tour"] = tour
        j.cast_tour(st, rng)
        names = {j.resolve_stage(st, j.STAGE_BY_ID[i])["name"] for i in j.RIVAL_SLOTS}
        assert len(names) == 3                              # three different rivals each tour
        seen_rivals |= set(st["cast"][i] for i in j.RIVAL_SLOTS)
        returning_seen |= any(j.resolve_stage(st, j.STAGE_BY_ID[i])["returning"] for i in j.RIVAL_SLOTS)
        # a rival who is not yet met comes before anyone returns
        if len(seen_rivals) < 25 - 3:
            assert not any(j.resolve_stage(st, j.STAGE_BY_ID[i])["returning"] for i in j.RIVAL_SLOTS)
    assert len(seen_rivals) >= 22                            # everyone shows up before long
    assert returning_seen                                    # and then they come back


def test_recast_stage_keeps_slot_levels_and_runs_a_full_fight():
    import random
    st = j.default_state()
    st["tour"] = 1
    j.cast_tour(st, random.Random(1))
    for sid in j.RIVAL_SLOTS + j.ELITE_SLOTS:
        orig = j.STAGE_BY_ID[sid]
        res = j.resolve_stage(st, orig)
        assert [t[-1] for t in res["team"]] == [t[-1] for t in orig["team"]]
    st["stage"] = 0
    fight = j.start_fight(st, 10, ["Fire"])
    assert fight["stage_id"] == "rival1" and len(fight["team"]) == len(j.STAGE_BY_ID["rival1"]["team"])
    kind = None
    while kind not in ("won", "cycle"):
        kind, _ = j.advance(st)
    assert 25 <= st["wild_needed"] <= 30


def test_recast_text_never_mentions_an_original_rival_who_is_not_cast():
    import random
    originals = {"Kai": "orig:rival1", "Mira": "orig:rival2", "Dax": "orig:rival3"}
    for seed in range(60):
        st = j.default_state()
        st["tour"] = 1
        j.cast_tour(st, random.Random(seed))
        cast_keys = set(st["cast"].values())
        for stage in j.stages_for(st):
            for field in ("intro", "win", "lose", "teaser", "last"):
                for name, key in originals.items():
                    if name in stage[field] and key not in cast_keys:
                        raise AssertionError(f"seed {seed}: {stage['id']} {field} mentions {name}")
