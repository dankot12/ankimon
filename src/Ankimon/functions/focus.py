"""Streak rules: correct answers in a row power up your attack.

* 3 in a row: your next hit is a critical hit (half as much damage again).
* 6 in a row: your Pokemon attacks twice, and the first hit is critical.

Answering "Again" resets both. The two are counted separately, so using a
critical hit does not push the double attack further away.

Pure logic: no Anki, no Qt.
"""

CRIT_AT = 3
DOUBLE_AT = 6


class Focus:
    def __init__(self):
        self.crit_charge = 0
        self.double_charge = 0

    def record(self, grade):
        """Count one answered card."""
        if grade == "again":
            self.crit_charge = self.double_charge = 0
        else:
            self.crit_charge = min(CRIT_AT, self.crit_charge + 1)
            self.double_charge = min(DOUBLE_AT, self.double_charge + 1)

    @property
    def crit_ready(self):
        return self.crit_charge >= CRIT_AT or self.double_ready

    @property
    def double_ready(self):
        return self.double_charge >= DOUBLE_AT

    def spend_crit(self):
        self.crit_charge = 0

    def spend_double(self):
        self.double_charge = 0

    def bar(self):
        return "Focus " + "●" * self.double_charge + "○" * (DOUBLE_AT - self.double_charge)


def damage_to(instructions, side):
    """Total damage one side takes in a list of engine instructions."""
    return sum(i[2] for i in instructions if list(i[0:2]) == ["damage", side] and i[2] > 0)


def apply(focus, results, simulate_again):
    """Apply a charged critical hit and/or second attack to an engine result.

    ``results`` is what the engine returned: ``results[0]["instructions"]``
    lists what happened and ``results[1]`` is the new battle state; both are
    updated. ``simulate_again(state, full_reset)`` runs the player's move once
    more with the enemy standing still.

    Returns (results, hits) where ``hits`` is a list of
    ``{"damage": int, "critical": bool}``, one per attack the player made.
    A charge is only spent when it actually does something.
    """
    results = list(results)
    instructions = results[0]["instructions"]
    state = results[1]
    double = focus.double_ready
    first = damage_to(instructions, "opponent")
    hit = {"damage": first, "critical": False}

    if focus.crit_ready and first > 0:
        bonus = min(max(1, first // 2), max(0, state.opponent.active.hp))
        if bonus:
            state.opponent.active.hp -= bonus
            instructions.append(["damage", "opponent", bonus])
            hit = {"damage": first + bonus, "critical": True}
            focus.spend_crit()
    hits = [hit]

    # Only an attack that did damage is repeated: using Sunny Day twice is no bonus.
    if double and first > 0 and state.opponent.active.hp > 0 and state.user.active.hp > 0:
        again = simulate_again(state, results[4])
        extra = again[0]["instructions"]
        instructions.extend(extra)
        results[1], results[4] = again[1], again[4]
        hits.append({"damage": damage_to(extra, "opponent"), "critical": False})
        focus.spend_double()
    return tuple(results), hits
