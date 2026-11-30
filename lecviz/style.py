"""The base scene for every slide: 3b1b palette, slide helpers, and a layout linter.

Scenes do `from lecviz.style import *`, which also brings in all of Manim.
"""
import json
import os

from manim import *

BG = "#000000"
INK = WHITE
MUTED = GREY_B
# Manim's named colors are 3b1b's. These names give them a job, so a concept keeps
# its color for the whole deck; bind concepts to them in scenes/common.py.
PRIMARY, SECONDARY, ACCENT, ALERT, GOOD = BLUE_C, TEAL_C, YELLOW_C, RED_C, GREEN_C

config.background_color = BG

MIN_FONT_SIZE = 22  # below this, text will not read from the back of a lecture hall
_OVERLAP_LIMIT = 0.08


def _visible(mob):
    return any(m.get_fill_opacity() > 0.05 or m.get_stroke_opacity() > 0.05 for m in mob.family_members_with_points())


def _text_mobjects(mobs):
    for mob in mobs:
        if isinstance(mob, (Text, MarkupText, SingleStringMathTex)):
            if mob.has_points() or mob.submobjects:
                yield mob
        else:
            yield from _text_mobjects(mob.submobjects)


def _box(mob):
    return (mob.get_left()[0], mob.get_bottom()[1], mob.get_right()[0], mob.get_top()[1])


def _label(mob):
    text = getattr(mob, "text", None) or getattr(mob, "tex_string", None) or type(mob).__name__
    return " ".join(str(text).split())[:40]


def layout_problems(mobs):
    """Off-frame text, colliding text and text too small to read. Pure geometry, no rendering."""
    texts = [m for m in _text_mobjects(mobs) if _visible(m) and m.width > 0 and m.height > 0]
    problems = []
    x_max, y_max = config.frame_x_radius, config.frame_y_radius
    for mob in texts:
        x0, y0, x1, y1 = _box(mob)
        if x0 < -x_max or x1 > x_max or y0 < -y_max or y1 > y_max:
            problems.append(f"off frame: '{_label(mob)}'")
        size = getattr(mob, "font_size", None)
        if isinstance(mob, (Text, MarkupText, Tex, MathTex)) and size and size < MIN_FONT_SIZE:
            problems.append(f"small text ({size:.0f}): '{_label(mob)}'")
    for i, a in enumerate(texts):
        for b in texts[i + 1:]:
            ax0, ay0, ax1, ay1 = _box(a)
            bx0, by0, bx1, by1 = _box(b)
            w, h = min(ax1, bx1) - max(ax0, bx0), min(ay1, by1) - max(ay0, by0)
            if w > 0 and h > 0 and w * h > _OVERLAP_LIMIT * min(a.width * a.height, b.width * b.height):
                problems.append(f"overlap: '{_label(a)}' and '{_label(b)}'")
    return problems


class SlideScene(Scene):
    """Lints the layout after every animation, because Claude reviews sampled frames and can miss the rest."""

    def setup(self):
        self.camera.background_color = BG
        self._lint = {}
        self._beat = 0

    def play(self, *args, **kwargs):
        super().play(*args, **kwargs)
        self._beat += 1
        self._record()

    def _record(self):
        for problem in layout_problems(self.mobjects):
            self._lint.setdefault(problem, self._beat)

    def tear_down(self):
        self._record()
        path = os.environ.get("LECVIZ_LINT")
        if path:
            with open(path, "w") as f:
                json.dump([{"problem": p, "after_animation": b} for p, b in self._lint.items()], f, indent=2)
        super().tear_down()

    def slide_title(self, text, color=INK, font_size=46):
        """Top-of-slide heading in Computer Modern. Keep it short."""
        return Tex(text, color=color, font_size=font_size).to_edge(UP, buff=0.4)

    def beat(self, seconds=1.0):
        """A deliberate pause so the viewer can absorb what just happened."""
        self.wait(seconds)


__all__ = [n for n in dir() if not n.startswith("_")]
