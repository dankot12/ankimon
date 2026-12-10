"""Emerald-style battle animation for the Ankimon window.

A turn is described as a list of actions, turned into a list of frames, and
played by repainting the battle scene once per frame. Each frame is a dict the
window reads while painting: sprite offsets and fading, the HP to show, a
type-coloured move effect, a hit flash, the message text and a sound.

``build_frames`` is pure so it can be tested without a window.
"""
import math
import random

from aqt.qt import Qt, QTimer
from PyQt6.QtGui import QColor, QPen

FRAME_MS = {"normal": 34, "fast": 14}

FX_COLORS = {
    "fire": ((255, 110, 30), (255, 210, 70)), "water": ((60, 130, 255), (180, 225, 255)),
    "grass": ((70, 180, 60), (170, 230, 90)), "electric": ((255, 235, 60), (255, 255, 210)),
    "ice": ((160, 225, 255), (255, 255, 255)), "fighting": ((200, 70, 50), (250, 200, 120)),
    "poison": ((170, 60, 200), (225, 150, 245)), "ground": ((190, 150, 80), (120, 90, 50)),
    "flying": ((200, 215, 255), (255, 255, 255)), "psychic": ((250, 100, 170), (255, 195, 225)),
    "bug": ((160, 200, 50), (215, 240, 100)), "rock": ((170, 150, 110), (115, 100, 70)),
    "ghost": ((110, 75, 165), (175, 145, 215)), "dragon": ((95, 85, 235), (165, 155, 255)),
    "dark": ((70, 50, 95), (135, 110, 155)), "steel": ((180, 190, 200), (245, 248, 252)),
    "fairy": ((255, 155, 210), (255, 225, 242)), "normal": ((255, 255, 255), (240, 225, 150)),
}
FX_STYLES = {
    "fire": "rise", "water": "fall", "ice": "fall", "poison": "fall", "grass": "leaves",
    "bug": "leaves", "electric": "bolts", "psychic": "rings", "fairy": "rings",
    "ghost": "rings", "dragon": "rings",
}


def build_frames(turn):
    """Frames for one turn.

    ``turn`` is a dict with ``player`` and ``enemy`` names, ``hp`` before the
    turn (``{"player": n, "enemy": n}``), ``final_hp`` after it, and
    ``actions``: dicts with ``who``, ``move``, ``type``, ``category``,
    ``damage``, ``critical``, ``effectiveness`` and ``second``.
    """
    current = dict(turn["hp"])
    state = {"text": ""}
    frames = []

    def add(count=1, **extra):
        for _ in range(count):
            frame = {"hp": dict(current), "text": state["text"]}
            frame.update(extra)
            frames.append(frame)

    def typed(message, hold=8):
        for end in range(3, len(message) + 3, 3):
            state["text"] = message[:end]
            add()
        state["text"] = message
        add(hold)

    for action in turn["actions"]:
        who = action["who"]
        target = "enemy" if who == "player" else "player"
        if current[who] <= 0 or current[target] <= 0:
            break
        name = turn[who]
        if action.get("second"):
            typed(f"{name} is in the zone and moves again!", 6)
        typed(f"{name} used {action['move']}!", 6)
        forward = 1 if who == "player" else -1
        if action["category"] == "Physical":
            for t in (0.3, 0.7, 1.0, 0.6, 0.2, 0):
                add(**{f"{who}_dx": forward * 80 * t, f"{who}_dy": -forward * 28 * t})
        damage = action["damage"]
        if damage <= 0 and action["category"] != "Status":
            for dx, dy in ((-14, 10), (-28, 16), (-14, 10), (0, 0)):
                add(**{f"{target}_dx": dx * forward, f"{target}_dy": dy * forward})
            typed("But nothing happened...", 8)
            continue
        effect_on = target if damage > 0 else who
        for i in range(10):
            add(fx={"type": action["type"], "t": i / 9.0, "target": effect_on})
        if damage <= 0:
            continue
        effectiveness = action.get("effectiveness", 1)
        if effectiveness > 1 or action.get("critical"):
            sound = "HurtSuper"
        elif effectiveness < 1:
            sound = "HurtNotEffective"
        else:
            sound = "HurtNormal"
        for i in range(6):
            extra = {f"{target}_op": 0.2 if i % 2 == 0 else 1.0}
            if i < 2:
                extra["hit"] = target
            if i == 0:
                extra["sound"] = sound
            add(**extra)
        start, end = current[target], max(0, current[target] - damage)
        for i in range(1, 9):
            current[target] = int(round(start + (end - start) * i / 8.0))
            add()
        if action.get("critical"):
            typed("A critical hit!", 6)
        if effectiveness > 1:
            typed("It's super effective!", 8)
        elif 0 < effectiveness < 1:
            typed("It's not very effective...", 8)

    # Healing, poison and the like are not actions: settle on the real HP.
    final = turn["final_hp"]
    current.update(final)
    for side in ("enemy", "player"):
        if final[side] <= 0:
            typed(f"{turn[side]} fainted!", 2)
            for i in range(1, 9):
                add(**{f"{side}_dy": i * 9, f"{side}_op": 1.0 - i / 8.0},
                    **({"sound": "Fainted"} if i == 1 else {}))
            add(6, **{f"{side}_op": 0.0})
    add(4)
    return frames


class Animator:
    """Plays frames on a window, then runs whatever the game asked to show meanwhile."""

    def __init__(self, window, play_sound):
        self.window = window
        self.play_sound = play_sound
        self.frames = []
        self.frame = {}
        self.actors = None       # (main, enemy) as they were during the turn
        self.pending = None      # (view name, callback) to show afterwards
        self.generation = 0

    @property
    def active(self):
        return self.actors is not None

    def start(self, frames, actors, mode):
        self.finish()
        if not frames:
            return
        self.frames = list(frames)
        self.actors = actors
        self.generation += 1
        self._step(self.generation, FRAME_MS.get(mode, FRAME_MS["normal"]))

    def defer(self, view, callback):
        """Hold a screen change until the animation ends.

        A plain battle repaint never replaces a held catch screen or a held
        new encounter, which matter more.
        """
        if view == "battle" and self.pending and self.pending[0] != "battle":
            return
        self.pending = (view, callback)

    def finish(self):
        """Skip to the end and show the held screen."""
        if not self.active:
            return
        self.generation += 1
        self.frames, self.frame, self.actors = [], {}, None
        pending, self.pending = self.pending, None
        if pending:
            pending[1]()

    def _step(self, generation, delay):
        if generation != self.generation:
            return
        try:
            if not self.frames or not self.window.isVisible():
                self.finish()
                return
            self.frame = self.frames.pop(0)
            if self.frame.get("sound"):
                self.play_sound(self.frame["sound"])
            self.window.paint_animation_frame()
        except RuntimeError:          # the window was closed
            self.actors = None
            return
        except Exception as e:        # an animation must never break a battle
            print(f"[Ankimon] Animation stopped: {e}")
            self.finish()
            return
        QTimer.singleShot(delay, lambda: self._step(generation, delay))


def draw_effects(painter, frame, side, cx, cy):
    """Move effect and hit flash over the sprite centred on (cx, cy)."""
    fx = frame.get("fx")
    if fx and fx.get("target") == side:
        _draw_move_fx(painter, cx, cy, fx["type"], fx["t"])
    if frame.get("hit") == side:
        painter.save()
        painter.setOpacity(0.8)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(255, 240, 150))
        painter.drawEllipse(cx - 34, cy - 34, 68, 68)
        painter.setBrush(QColor(255, 255, 255))
        painter.drawEllipse(cx - 16, cy - 16, 32, 32)
        painter.restore()


def _draw_move_fx(painter, cx, cy, move_type, t):
    """Procedural, type-coloured effect; t runs 0..1."""
    key = str(move_type).lower()
    c1, c2 = FX_COLORS.get(key, FX_COLORS["normal"])
    style = FX_STYLES.get(key, "burst")
    rnd = random.Random(7)
    painter.save()
    painter.setPen(Qt.PenStyle.NoPen)
    fade = 1.0 - max(0.0, (t - 0.6) / 0.4)
    painter.setOpacity(max(0.0, fade))
    if style in ("rise", "fall"):
        for i in range(14):
            ox = rnd.uniform(-34, 34)
            painter.setBrush(QColor(*(c1 if i % 2 else c2)))
            if style == "rise":
                r = rnd.uniform(5, 11) * (1.2 - t * 0.6)
                y = cy + 30 - (t * 70 + rnd.uniform(0, 25)) % 70
                painter.drawEllipse(int(cx + ox), int(y), int(r * 2), int(r * 2))
            else:
                y = cy - 50 + (t * 100 + rnd.uniform(0, 30)) % 100
                painter.drawEllipse(int(cx + ox), int(y), 9, 12)
    elif style == "leaves":
        for i in range(12):
            angle = rnd.uniform(0, 6.28) + t * 5
            radius = 12 + t * 38
            painter.setBrush(QColor(*(c1 if i % 2 else c2)))
            painter.save()
            painter.translate(cx + math.cos(angle) * radius, cy + math.sin(angle) * radius)
            painter.rotate(math.degrees(angle) + t * 300)
            painter.drawEllipse(-8, -4, 16, 8)
            painter.restore()
    elif style == "bolts":
        painter.setPen(QPen(QColor(*c1), 4))
        for k in range(3):
            x0, y0 = cx - 40 + k * 40 + rnd.uniform(-8, 8), cy - 60
            points = [(x0, y0)]
            for j in range(1, 6):
                points.append((x0 + (14 if (j + int(t * 20) + k) % 2 else -14), y0 + j * 24))
            for (xa, ya), (xb, yb) in zip(points, points[1:]):
                painter.drawLine(int(xa), int(ya), int(xb), int(yb))
    elif style == "rings":
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for k in range(3):
            radius = 8 + ((t + k / 3.0) % 1.0) * 52
            painter.setPen(QPen(QColor(*(c1 if k % 2 else c2)), 4))
            painter.drawEllipse(int(cx - radius), int(cy - radius), int(radius * 2), int(radius * 2))
    else:  # radial burst
        painter.setPen(QPen(QColor(*c1), 5))
        for i in range(10):
            angle = i * 0.628 + 0.3
            r0, r1 = 10 + t * 10, 24 + t * 46
            painter.drawLine(int(cx + math.cos(angle) * r0), int(cy + math.sin(angle) * r0),
                             int(cx + math.cos(angle) * r1), int(cy + math.sin(angle) * r1))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(*c2))
        size = int(12 + 28 * (1 - t))
        painter.drawEllipse(cx - size // 2, cy - size // 2, size, size)
    painter.restore()
