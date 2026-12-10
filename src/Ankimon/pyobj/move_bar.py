"""Move buttons and the Gym Journey button under the battle scene.

Pick a move and it is used every round until you pick another one. With nothing
picked, the game chooses for you as before.
"""
from aqt import mw
from aqt.qt import QGridLayout, QLabel, QMessageBox, QPushButton, Qt, QWidget

from ..functions import journey
from ..functions.pokedex_functions import find_details_move
from ..move_names import format_move_name
from ..services import services

KEY_LABELS = ("X", "Y", "A", "B")
_PICKED = "background-color: rgb(247,220,111); color: black; font-weight: bold; padding: 5px;"
_PLAIN = "background-color: rgb(70,70,70); color: white; padding: 5px;"


def _moves():
    return list(getattr(services.main_pokemon, "attacks", None) or [])[:4]


def picked_move():
    """The player's chosen move, if the active Pokemon still knows it."""
    chosen = getattr(services.tracker, "chosen_move", None)
    return chosen if chosen in _moves() else None


def journey_label(state):
    if journey.fight_active(state):
        return "Gym Journey: battle underway (see progress)"
    if journey.is_complete(state):
        return "Gym Journey: progress"
    left = journey.wild_remaining(state)
    if left:
        return f"Gym Journey: {left} wild battles until the next challenger"
    return "Gym Journey: Challenge Next!"


class MoveBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        grid = QGridLayout(self)
        grid.setContentsMargins(6, 4, 6, 10)
        self.buttons = []
        for i in range(4):
            button = self._button(lambda _=False, index=i: choose_move(index))
            grid.addWidget(button, 0, i)
            self.buttons.append(button)
        self.status = QLabel()
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status.setStyleSheet("color: rgb(247,220,111);")
        grid.addWidget(self.status, 1, 0, 1, 4)
        self.journey_button = self._button(open_journey)
        grid.addWidget(self.journey_button, 2, 0, 1, 4)

    def _button(self, on_click):
        button = QPushButton()
        # Keys must keep going to the window, not to whichever button was clicked.
        button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        button.clicked.connect(on_click)
        return button

    def refresh(self):
        moves, chosen = _moves(), picked_move()
        for i, button in enumerate(self.buttons):
            known = i < len(moves)
            button.setEnabled(known)
            button.setText(f"{KEY_LABELS[i]}: {format_move_name(moves[i])}" if known else "-")
            button.setStyleSheet(_PICKED if known and moves[i] == chosen else _PLAIN)
        self.status.setText(
            f"Using {format_move_name(chosen)} every round (click it again to stop)"
            if chosen
            else "No move picked: the game chooses for you"
        )
        try:
            from .. import journey_mode

            self.journey_button.setText(journey_label(journey_mode.load_state()))
        except Exception as e:
            print(f"[Ankimon] Could not read the Gym Journey: {e}")
        self.journey_button.setStyleSheet(_PLAIN)


def _refresh_window():
    bar = getattr(services.test_window, "move_bar", None)
    if not isinstance(bar, MoveBar):  # no window, or a headless stand-in
        return False
    try:
        bar.refresh()
        return services.test_window.isVisible()
    except RuntimeError:  # the window has been deleted
        return False


def choose_move(index):
    """Pick move number ``index``; picking it again goes back to automatic."""
    moves = _moves()
    if services.tracker is None or not 0 <= index < len(moves):
        return False
    move = None if moves[index] == picked_move() else moves[index]
    services.tracker.chosen_move = move
    if not _refresh_window():
        _say(f"Next move: {format_move_name(move)}" if move else "Moves: automatic")
    return True


def _say(text):
    if mw is None:  # headless
        return
    from aqt.utils import tooltip

    tooltip(text)


def open_journey():
    from .. import journey_mode

    state = journey_mode.load_state()
    if journey.ready(state) and not journey.fight_active(state):
        if journey_mode.start_fight() and mw.state != "review":
            mw.moveToState("review")
    else:
        journey_mode.show_progress()
    _refresh_window()


def show_move_info():
    """Shift+H: describe the active Pokemon's moves."""
    lines = []
    for key, name in zip(KEY_LABELS, _moves()):
        move = find_details_move(name) or {}
        accuracy = move.get("accuracy")
        accuracy = "-" if accuracy is True or accuracy is None else f"{accuracy}%"
        lines.append(
            f"<b>{key}: {format_move_name(name)}</b>: {move.get('type', '?')}, "
            f"{move.get('category', '?')}, Power {move.get('basePower') or '-'}, "
            f"Accuracy {accuracy}<br>{move.get('shortDesc') or move.get('desc') or ''}"
        )
    box = QMessageBox(mw)
    box.setWindowTitle("Moves")
    box.setTextFormat(Qt.TextFormat.RichText)
    box.setText("<br><br>".join(lines) or "Your Pokemon has no moves yet.")
    box.exec()


_LETTER_KEYS = (Qt.Key.Key_X, Qt.Key.Key_Y, Qt.Key.Key_A, Qt.Key.Key_B)
_NUMBER_KEYS = (Qt.Key.Key_1, Qt.Key.Key_2, Qt.Key.Key_3, Qt.Key.Key_4)
_CHORDS = (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.AltModifier
           | Qt.KeyboardModifier.MetaModifier)


def _is_help_key(event):
    return (event.key() == Qt.Key.Key_H
            and bool(event.modifiers() & Qt.KeyboardModifier.ShiftModifier))


def wants_key(event):
    """Is this a key the Ankimon window uses itself?"""
    if event.modifiers() & _CHORDS:
        return False  # Ctrl/Cmd shortcuts still belong to Anki
    return _is_help_key(event) or event.key() in _LETTER_KEYS + _NUMBER_KEYS


def handle_key(event):
    """Keys in the Ankimon window: 1-4 or X/Y/A/B pick a move, Shift+H explains."""
    if not wants_key(event):
        return False
    if _is_help_key(event):
        show_move_info()
        return True
    key = event.key()
    keys = _LETTER_KEYS if key in _LETTER_KEYS else _NUMBER_KEYS
    return choose_move(keys.index(key))


def add_reviewer_shortcuts(state, shortcuts):
    """While reviewing: Shift+X/Y/A/B pick moves (1-4 stay as answer buttons)."""
    if state != "review":
        return
    shortcuts.append(("Shift+H", show_move_info))
    for i, key in enumerate(KEY_LABELS):
        shortcuts.append((f"Shift+{key}", lambda index=i: choose_move(index)))
