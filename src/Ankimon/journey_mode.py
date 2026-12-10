"""Gym Journey and fainting recovery, wired into the game.

The rules live in functions/journey.py and functions/recovery.py. This module
connects them to the database, the battle and the windows. It imports no Qt at
module level, so the headless harness can load it.

Progress is stored in the Ankimon database, so it is included in backups.
"""
import json
import shutil

from .functions import journey, recovery
from .services import services
from .resources import addon_dir, user_path, badges_path

JOURNEY_KEY = "gym_journey"
RESTING_KEY = "resting_pokemon"


# ---- storage ---------------------------------------------------------------

def load_state():
    db = services.db
    saved = db.get_user_data(JOURNEY_KEY, None) if db is not None else None
    state = journey.default_state()
    if isinstance(saved, dict):
        state.update(saved)
    return state


def save_state(state):
    if services.db is not None:
        services.db.set_user_data(JOURNEY_KEY, state)


def load_resting():
    db = services.db
    saved = db.get_user_data(RESTING_KEY, {}) if db is not None else {}
    if not isinstance(saved, dict):
        return {}
    return {str(k): int(v) for k, v in saved.items() if int(v) > 0}


def save_resting(resting):
    if services.db is not None:
        services.db.set_user_data(RESTING_KEY, resting)


def is_resting(individual_id):
    return str(individual_id) in load_resting()


def fight_active():
    try:
        return journey.fight_active(load_state())
    except Exception:
        return False


# ---- start-up --------------------------------------------------------------

def setup():
    """Bring over pre-database save files and make sure badge art exists."""
    _import_old_journey()
    _import_old_resting()
    _install_badge_sprites()
    for badge in load_state().get("badges", []):  # badges won before stones existed
        _give_stone(badge)


def _import_old_journey():
    db = services.db
    old = user_path / "journey.json"
    if db is None or db.get_user_data(JOURNEY_KEY, None) is not None or not old.is_file():
        return
    state = journey.load_state(str(old))
    save_state(state)
    # The old gym badges were numbered 68-76; they are 101-109 now.
    for badge_id in range(68, 77):
        db.execute("DELETE FROM badges WHERE badge_id = ?", (str(badge_id),))
        if services.achievements is not None:
            services.achievements[str(badge_id)] = False
    db._get_connection().commit()
    for name in state.get("badges", []):
        if name in journey.BADGE_IDS:
            _award(journey.BADGE_IDS[name])


def _import_old_resting():
    db = services.db
    old = user_path / "recovery.json"
    if db is None or db.get_user_data(RESTING_KEY, None) is not None or not old.is_file():
        return
    save_resting(recovery.load(str(old)))


def _install_badge_sprites():
    source = addon_dir / "addon_sprites" / "journey_badges"
    if not source.is_dir():
        return
    try:
        badges_path.mkdir(parents=True, exist_ok=True)
        for png in source.glob("*.png"):
            if not (badges_path / png.name).exists():
                shutil.copy(png, badges_path / png.name)
    except OSError as e:
        print(f"[Ankimon] Could not install journey badge sprites: {e}")


# ---- messages --------------------------------------------------------------

def _popup(html):
    try:
        from aqt.utils import showInfo

        showInfo(html, textFormat="rich")
    except Exception:
        print(f"[Ankimon] {html}")


def _toast(text, color="#6A4DAC"):
    try:
        from .functions.drawing_utils import tooltipWithColour

        tooltipWithColour(text, color)
    except Exception:
        print(f"[Ankimon] {text}")


def _award(badge_id):
    """Add a badge to the achievements. True if it was new."""
    from .functions.badges_functions import check_for_badge, receive_badge

    achievements = services.achievements
    if achievements is None or check_for_badge(achievements, badge_id):
        return False
    receive_badge(badge_id, achievements)
    return True


# Each badge comes with an evolution stone, once.
BADGE_STONES = {
    "Stone Badge": "moon-stone", "Knuckle Badge": "dusk-stone",
    "Dynamo Badge": "thunder-stone", "Heat Badge": "fire-stone",
    "Balance Badge": "sun-stone", "Feather Badge": "shiny-stone",
    "Mind Badge": "dawn-stone", "Rain Badge": "water-stone",
    "Champion": "leaf-stone",
}
STONES_KEY = "gym_stones"


def _give_stone(badge):
    """Give the badge's stone unless it was already given. Returns its name."""
    db = services.db
    if db is None or badge not in BADGE_STONES:
        return None
    given = list(db.get_user_data(STONES_KEY, None) or [])
    if badge in given:
        return None
    from .utils import give_item

    give_item(BADGE_STONES[badge])
    db.set_user_data(STONES_KEY, given + [badge])
    return BADGE_STONES[badge]


# ---- the journey -----------------------------------------------------------

def apply_trainer_pokemon(pokemon_data):
    """During a story fight, turn a generated encounter into the trainer's Pokemon."""
    state = load_state()
    if not journey.fight_active(state):
        return None
    from .functions.pokedex_functions import (
        get_all_pokemon_moves,
        get_base_experience,
        get_effort_values,
        get_growth_rate,
        search_pokedex,
    )

    member = journey.current_member(state)
    stage = journey.stage_for(state, state["fight"]["stage_id"])
    name, level = member["species"], member["level"]
    pokemon_id = int(search_pokedex(name, "actual_id"))
    abilities = search_pokedex(name, "abilities") or {}
    numbered = [v for k, v in abilities.items() if str(k).isdigit()]
    moves = get_all_pokemon_moves(name, level) or ["tackle"]
    stats = ("hp", "atk", "def", "spa", "spd", "spe")
    base_stats = search_pokedex(name, "baseStats")
    pokemon_data.update(
        name=name,
        id=pokemon_id,
        level=level,
        ability=numbered[0] if numbered else "no_ability",
        type=search_pokedex(name, "types"),
        base_stats=base_stats,
        battle_stats=base_stats,
        attacks=moves[-4:],
        base_experience=get_base_experience(pokemon_id),
        growth_rate=get_growth_rate(search_pokedex(name, "species_id") or pokemon_id),
        ev_yield=get_effort_values(pokemon_id),
        ev={s: 0 for s in stats},
        iv={s: 15 for s in stats},
        nature="serious",
        tier="Normal",
        shiny=False,
    )
    index, total = state["fight"]["index"], len(state["fight"]["team"])
    if total > 1 and index == total - 1 and stage.get("last"):
        return stage["last"]
    if index == 0:
        return f"{stage['name']} wants to battle!"
    return f"{stage['name']} sent out {name.capitalize()}! {index + 1}/{total}"


def advance_after_enemy_faint():
    """The trainer's Pokemon fainted. Move on, and celebrate if the stage is won."""
    state = load_state()
    kind, info = journey.advance(state)
    save_state(state)
    if kind == "next":
        return
    extra = ""
    badge = info.get("badge")
    badge_id = journey.BADGE_IDS.get(badge)
    if badge_id is not None and _award(badge_id):
        art = (badges_path / f"{badge_id}.png").as_uri()
        extra = f"<br><br><img src='{art}' width='96'><br><b>You received the {badge}!</b>"
    stone = _give_stone(badge)
    if stone:
        extra += f"<br><b>Reward: a {stone.replace('-', ' ').title()}</b> (it's in your Item Bag)"
    nxt = journey.current_stage(state)
    if nxt:
        extra += f"<br><br>Next: {nxt['title']}: {nxt['name']}"
    teaser = f"<br><br><i>{info['teaser']}</i>" if info.get("teaser") else ""
    _popup(f"{info['win']}{teaser}{extra}")
    if kind == "cycle":
        arc = journey.tour_arc(state["tour"], journey.tour_names(state))
        _popup(f"<b>Tour {state['tour'] + 1}: {arc['title']}</b><br><br>{arc['premise']}")


def note_wild_resolved():
    """A wild Pokemon was caught or defeated."""
    state = load_state()
    if journey.fight_active(state):
        return
    before = journey.wild_remaining(state)
    ready_now = journey.note_wild_defeated(state)
    if journey.wild_remaining(state) != before:
        save_state(state)
    if ready_now:
        _toast("Your next challenger is ready! Ankimon > Game > Gym Journey: Challenge Next")


def start_fight():
    """Menu action. Returns True if a story fight has begun."""
    from .functions.encounter_functions import new_pokemon

    state = load_state()
    if journey.fight_active(state):
        _toast("A journey battle is already underway.")
        return False
    if not journey.ready(state):
        _popup(f"Your next challenger isn't ready yet. Battle {journey.wild_remaining(state)} "
               "more wild Pokemon (defeat or catch them) first!")
        return False
    main = services.main_pokemon
    stage = journey.current_stage(state)
    journey.start_fight(state, main.level, main.type)
    first_time = not state["wins"] and not state.get("prologue_seen")
    state["prologue_seen"] = True
    save_state(state)
    main.hp = main.current_hp = main.max_hp  # a Pokemon Center stop before every big fight

    if first_time:
        _popup(journey.PROLOGUE)
    note = ""
    tour = state.get("tour", 0)
    if tour:
        names = journey.tour_names(state)
        arc = journey.tour_arc(tour, names)
        heading = f"<b>Tour {tour + 1}: {arc['title']}</b><br><br>"
        if state["stage"] == 0:
            _popup(f"{heading}{arc['premise']}")
        note = heading
        line = journey.tour_line(tour, journey.stage_for(state, stage["id"]), names)
        if line:
            note += f"{line}<br><br>"
    shown = journey.stage_for(state, stage["id"])
    if shown.get("returning"):
        note += (f"<b>A returning challenger!</b> {shown['name']} has been training since you "
                 "last met, and remembers exactly how it went.<br><br>")
    _popup(f"{note}<b>{shown['title']}: {shown['name']}</b><br><br>{shown['intro']}<br><br>"
           f"<i>Team: {len(shown['team'])} Pokemon. If your whole party faints you can try again.</i>")
    new_pokemon(services.enemy_pokemon, services.test_window, services.tracker,
                services.reviewer, update_hud=True)
    return True


def progress_html():
    state = load_state()
    rows = []
    for i, stage in enumerate(journey.stages_for(state)):
        if i < state["stage"]:
            mark, extra = "&#10003;", f" &mdash; {stage['badge']}" if stage["badge"] else ""
        elif i == state["stage"]:
            mark, extra = "&#9654;", " &mdash; <b>next</b>"
        else:
            mark, extra = "&#9675;", ""
        rows.append(f"{mark} {stage['title']}: {stage['name']}{extra}")
    info = journey.summary(state)
    left = journey.wild_remaining(state)
    status = ("Next challenger ready: <b>yes</b>" if left == 0
              else f"Wild Pokemon to beat before the next challenger: <b>{left}</b>")
    return (f"<b>Tour {info['tour']}</b> &middot; Badges {info['badges']}/{info['total_badges']}"
            f"<br><br>{'<br>'.join(rows)}<br><br>{status}")


def show_progress():
    _popup(progress_html())


# ---- fainting and recovery -------------------------------------------------

def on_main_faint(main_pokemon):
    """Rest the fainted Pokemon and send out the next one.

    Returns True when a story fight carries on against the same enemy.
    """
    db = services.db
    if db is None:
        return False
    in_fight = fight_active()
    fainted_id = str(main_pokemon.individual_id)
    fainted_name = str(main_pokemon.name).capitalize()
    resting = load_resting()
    team_ids = [str(m.get("individual_id")) for m in db.get_team()]
    collection = db.get_all_pokemon()
    kind, replacement = recovery.faint(resting, fainted_id, collection, team_ids,
                                       trainer_fight=in_fight)
    if replacement is not None and not _send_out(main_pokemon, replacement["individual_id"]):
        # The switch could not be saved: keep fighting with the healed Pokemon.
        resting.pop(fainted_id, None)
        kind = "alone"
    save_resting(resting)
    name = str(main_pokemon.name).capitalize()
    if kind == "switch":
        _toast(f"{fainted_name} needs {recovery.REST_CARDS} cards of rest. Go, {name}!", "#E12939")
    elif kind == "wiped":
        _toast(f"Everyone was resting, so {name} got back up early.", "#E12939")
    if not in_fight:
        return False
    if kind == "switch":
        return True
    state = load_state()
    stage = journey.lose(state)
    save_state(state)
    _popup(f"{stage['lose']}<br><br>Your Pokemon fainted. Choose the challenge again from the "
           "Ankimon menu when you're ready.")
    return False


def _send_out(main_pokemon, individual_id):
    """Make this Pokemon the active one, fully healed."""
    from .functions.smart_team_switch import _load_candidate, _switch_to

    _, data = _load_candidate(main_pokemon, str(individual_id))
    if data is None or _switch_to(main_pokemon, str(individual_id), data, services.settings) is None:
        return False
    main_pokemon.hp = main_pokemon.current_hp = main_pokemon.max_hp
    services.db.update_pokemon_current_hp(str(individual_id), main_pokemon.max_hp)
    from . import battle_loop

    battle_loop._state.swap_turn_pending = False  # replacing a fainted Pokemon is free
    return True


def tick():
    """One card answered: everyone resting is a step closer to getting up."""
    resting = load_resting()
    if not resting:
        return
    done = recovery.tick(resting)
    save_resting(resting)
    names = []
    for individual_id in done:
        row = services.db.get_pokemon(individual_id)
        if row:
            names.append(str(row.get("name", "")).capitalize())
    if names:
        _toast(f"{', '.join(names)} recovered and can fight again!")


def revive_dialog():
    """Menu action: spend a berry, potion or revive on a resting Pokemon."""
    from aqt import mw
    from aqt.qt import QInputDialog

    db = services.db
    resting = load_resting()
    waiting = [row for row in (db.get_pokemon(i) for i in resting) if row]
    if not waiting:
        _popup("None of your Pokemon are resting.")
        return
    labels = [f"{n}. {str(p['name']).capitalize()} Lv {p['level']} "
              f"({resting[str(p['individual_id'])]} cards)" for n, p in enumerate(waiting, 1)]
    choice, ok = QInputDialog.getItem(mw, "Help a Pokemon recover", "Which Pokemon?", labels, 0, False)
    if not ok:
        return
    pokemon = waiting[labels.index(choice)]
    pid, name = str(pokemon["individual_id"]), str(pokemon["name"]).capitalize()
    usable = [i for i in db.get_all_items()
              if recovery.item_value(str(i.get("item_name") or i.get("item") or "")) and i.get("quantity", 0) > 0]
    if not usable:
        _popup(f"You have no berries, potions or revives. {name} will be ready in {resting[pid]} cards.")
        return
    names = [str(i.get("item_name") or i.get("item")) for i in usable]
    names.sort(key=lambda n: n not in recovery.REVIVES)
    options = []
    for item in names:
        value = recovery.item_value(item)
        effect = "back right away" if value >= resting[pid] else f"{value} cards sooner"
        options.append(f"{item.replace('-', ' ').title()} ({effect})")
    choice, ok = QInputDialog.getItem(mw, f"Help {name} recover", "Use:", options, 0, False)
    if not ok:
        return
    item = names[options.index(choice)]
    if recovery.use_item(resting, pid, item):
        save_resting(resting)
        db.update_item_quantity(item, -1)
        left = recovery.cards_left(resting, pid)
        _popup(f"{name} is ready to fight!" if not left else f"{name} will be ready in {left} cards.")
