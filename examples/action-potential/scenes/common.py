"""Shared colors, the membrane model, and drawing helpers for the action-potential deck."""
from functools import lru_cache

import numpy as np

from lecviz.style import *

# Color is meaning: one concept, one color, across every slide.
NA_COLOR = YELLOW_C      # sodium, and anything Na+ is doing (the active patch)
K_COLOR = BLUE_C         # potassium
V_COLOR = WHITE          # the voltage trace
TH_COLOR = RED_C         # threshold
STIM_COLOR = GREEN_C     # the stimulus
ABS_COLOR = MAROON_C     # absolute refractory
REL_COLOR = PURPLE_B     # relative refractory
MYELIN_COLOR = GREY_B
MEMBRANE_COLOR = GREY_D

REST, THRESHOLD, PEAK = -70, -55, 30   # the lecture's numbers, in mV
K_OPEN, K_CLOSED = 0.2, 0.02   # fractions of peak K+ conductance: opens late, closes slowly


def na_tex(extra="", font_size=30, color=NA_COLOR):
    return Tex(r"Na$^+$" + extra, font_size=font_size, color=color)


def k_tex(extra="", font_size=30, color=K_COLOR):
    return Tex(r"K$^+$" + extra, font_size=font_size, color=color)


# ---------------------------------------------------------------------------
# Membrane model: Hodgkin-Huxley kinetics, with the Na+ activation curve shifted
# 5 mV and E_Na = 47 so that threshold and peak land near the lecture's numbers,
# then offset so that rest sits at exactly -70 mV.
# ---------------------------------------------------------------------------
_DT, _M_SHIFT, _E_NA = 0.01, 5.0, 47.0


def _rates(V):
    W = V - _M_SHIFT
    return (0.1 * (W + 40) / (1 - np.exp(-(W + 40) / 10)), 4 * np.exp(-(W + 65) / 18),
            0.07 * np.exp(-(V + 65) / 20), 1 / (1 + np.exp(-(V + 35) / 10)),
            0.01 * (V + 55) / (1 - np.exp(-(V + 55) / 10)), 0.125 * np.exp(-(V + 65) / 80))


def _run(state, pulses, T):
    V, m, h, n = state
    N = int(round(T / _DT))
    out = np.zeros((N, 5))
    for i in range(N):
        t = i * _DT
        out[i] = t, V, m, h, n
        I = sum(a for s, d, a in pulses if s <= t < s + d)
        am, bm, ah, bh, an, bn = _rates(V)
        dV = I - 120 * m ** 3 * h * (V - _E_NA) - 36 * n ** 4 * (V + 77) - 0.3 * (V + 54.4)
        m += _DT * (am * (1 - m) - bm * m)
        h += _DT * (ah * (1 - h) - bh * h)
        n += _DT * (an * (1 - n) - bn * n)
        V += _DT * dV
    return out


@lru_cache(maxsize=None)
def _rest_state():
    am, bm, ah, bh, an, bn = _rates(-65.0)
    start = (-65.0, am / (am + bm), ah / (ah + bh), an / (an + bn))
    return tuple(_run(start, (), 200.0)[-1, 1:])


class Trace:
    """One simulated run. Voltages are in lecture mV, conductances are m^3 h and n^4."""

    def __init__(self, pulses=(), T=18.0):
        rest = _rest_state()
        run = _run(rest, pulses, T)
        self.t, self.T = run[:, 0], T
        self.v = run[:, 1] - rest[0] + REST
        self.h = run[:, 3]
        self.g_na = run[:, 2] ** 3 * run[:, 3]
        self.g_k = run[:, 4] ** 4
        self.g_k_rest = self.g_k[0]

    def at(self, arr, t):
        return float(np.interp(t, self.t, arr))

    def V(self, t):
        return self.at(self.v, t)

    def crossing(self, level=THRESHOLD):
        return float(self.t[np.argmax(self.v > level)])

    def t_peak(self):
        return float(self.t[np.argmax(self.v)])


@lru_cache(maxsize=None)
def trace(pulses=(), T=18.0):
    return Trace(pulses, T)


PULSE_START, PULSE_LEN = 1.0, 0.4   # short, so the end of the pulse leaves no shoulder on the rising spike


def pulse(strength, start=PULSE_START):
    return (start, PULSE_LEN, strength)


@lru_cache(maxsize=None)
def threshold_amp():
    """Smallest pulse that fires a spike, by bisection on the model itself."""
    lo, hi = 0.0, 300.0
    for _ in range(16):
        a = (lo + hi) / 2
        if trace((pulse(a),), 10.0).v.max() > -20:
            hi = a
        else:
            lo = a
    return hi


def spike():
    """The reference spike: a stimulus a little above threshold."""
    return trace((pulse(1.3 * threshold_amp()),), 18.0)


# ---------------------------------------------------------------------------
# Drawing helpers
# ---------------------------------------------------------------------------
def voltage_axes(x_length, y_length, t_max, y_min=-90, y_max=40):
    ax = Axes(x_range=[0, t_max, t_max], y_range=[0, y_max - y_min, y_max - y_min], x_length=x_length, y_length=y_length,
              tips=False, axis_config={"include_ticks": False, "color": MUTED, "stroke_width": 2})
    ax.vp = lambda t, u: ax.c2p(t, u - y_min)   # u in mV; keeps the time axis at the bottom
    ax.t_max = t_max
    return ax


def level_line(ax, u, color=MUTED, t0=0):
    return DashedLine(ax.vp(t0, u), ax.vp(ax.t_max, u), color=color, stroke_width=2, dash_length=0.1)


def tick_label(ax, u, text, color=MUTED, font_size=28):
    return MathTex(text, font_size=font_size, color=color).next_to(ax.vp(0, u), LEFT, buff=0.12)


def trace_line(ax, tr, t0, t1, color=V_COLOR, stroke_width=4):
    t1 = max(t1, t0 + 0.02)
    ts = np.arange(t0, t1, 0.05).tolist() + [t1]
    return VMobject(color=color, stroke_width=stroke_width).set_points_as_corners([ax.vp(t, tr.V(t)) for t in ts])


def na_state(tr, t):
    g = tr.at(tr.g_na, t) / tr.g_na.max()
    past_peak = t > tr.t[np.argmax(tr.g_na)]
    if past_peak and tr.at(tr.h, t) < 0.4 and g < 0.5:
        return "inactivated"
    if g > 0.0015:   # opens right at the threshold crossing in this model
        return "open"
    return "closed"


def k_level(tr, t):
    """Openness of the voltage-gated K+ channel, 0 to 1: a delayed opening, a slow closing."""
    g = (tr.at(tr.g_k, t) - tr.g_k_rest) / tr.g_k.max()
    if t < tr.t[np.argmax(tr.g_k)]:
        return max(0.0, (g - K_OPEN) / (1 - K_OPEN)) ** 0.5
    return max(0.0, g) ** 0.5 if g > K_CLOSED else 0.0


def k_state(tr, t):
    return "open" if k_level(tr, t) > 0 else "closed"


def channel(x, y, openness, color, plugged=False):
    """A pore in the membrane: two walls that part as it opens, with a plug when inactivated."""
    gap = 0.08 + 0.3 * openness
    g = VGroup(Rectangle(width=0.86, height=0.72, stroke_width=0, fill_color=BG, fill_opacity=1).move_to([x, y, 0]))
    for side in (-1, 1):
        g.add(RoundedRectangle(width=0.26, height=0.9, corner_radius=0.08, stroke_width=0, fill_color=color, fill_opacity=1)
              .move_to([x + side * (0.13 + gap / 2), y, 0]))
    # Always present, only hidden: always_redraw's become() garbles draw order if the number of parts changes.
    g.add(Dot([x, y, 0], radius=0.17, color=ABS_COLOR).set_opacity(1 if plugged else 0))
    return g


class ApPanel:
    """Membrane patch on the left and voltage trace on the right, driven by one time tracker."""

    Y_M, X_NA, X_K = -0.2, -5.15, -2.85

    def __init__(self, scene, tr, t_start):
        self.tr, self.t = tr, ValueTracker(t_start)
        t = self.t
        y = self.Y_M
        self.band = Rectangle(width=5.8, height=0.6, stroke_width=0, fill_color=MEMBRANE_COLOR, fill_opacity=1).move_to([-4.0, y, 0])
        self.outside = Tex("outside", font_size=30, color=MUTED).move_to([-4.0, y + 1.0, 0])
        self.inside = Tex("inside", font_size=30, color=MUTED).move_to([-4.0, y - 1.0, 0])
        self.na_name = Tex(r"voltage-gated\\Na$^+$ channel", font_size=28, color=NA_COLOR).move_to([self.X_NA, y + 2.6, 0])
        self.k_name = Tex(r"voltage-gated\\K$^+$ channel", font_size=28, color=K_COLOR).move_to([self.X_K, y + 2.6, 0])

        self.na_labels = {s: Tex(s, font_size=30, color=INK).move_to([self.X_NA, y - 2.35, 0]) for s in ("closed", "open", "inactivated")}
        self.k_labels = {s: Tex(s, font_size=30, color=INK).move_to([self.X_K, y - 2.35, 0]) for s in ("closed", "open")}

        def show_states(_):
            for s, m in self.na_labels.items():
                m.set_opacity(1 if s == na_state(tr, t.get_value()) else 0)
            for s, m in self.k_labels.items():
                m.set_opacity(1 if s == k_state(tr, t.get_value()) else 0)
        self.state_driver = VMobject().add_updater(show_states)
        show_states(None)

        self.na_gate = always_redraw(lambda: channel(self.X_NA, y, 0.35 if na_state(tr, t.get_value()) == "inactivated" else (tr.at(tr.g_na, t.get_value()) / tr.g_na.max()) ** 0.5, NA_COLOR,
                                                     na_state(tr, t.get_value()) == "inactivated"))
        self.k_gate = always_redraw(lambda: channel(self.X_K, y, self._k_open(), K_COLOR))

        self.na_stream = self._stream(self.X_NA, y + 1.75, y - 1.75, NA_COLOR,
                                      lambda: 0 if na_state(tr, t.get_value()) == "inactivated" else (tr.at(tr.g_na, t.get_value()) / tr.g_na.max()) ** 0.5)
        self.k_stream = self._stream(self.X_K, y - 1.75, y + 1.75, K_COLOR,
                                     self._k_open)

        ax = voltage_axes(6.6, 5.6, tr.T)
        ax.move_to([3.75, -0.55, 0])
        self.ax = ax
        self.guides = VGroup(level_line(ax, PEAK), level_line(ax, REST), level_line(ax, THRESHOLD, TH_COLOR))
        self.ticks = VGroup(tick_label(ax, PEAK, "+30"), tick_label(ax, REST, "-70"), tick_label(ax, THRESHOLD, "-55", TH_COLOR))
        self.mv = Tex("mV", font_size=28, color=MUTED).next_to(ax.vp(0, 40), UP, buff=0.1)
        self.time = Tex("time", font_size=28, color=MUTED).next_to(ax.vp(tr.T, -90), DOWN, buff=0.12, aligned_edge=RIGHT)
        self.line = always_redraw(lambda: trace_line(ax, tr, 0, t.get_value()))
        self.dot = always_redraw(lambda: Dot(ax.vp(t.get_value(), tr.V(t.get_value())), radius=0.09, color=V_COLOR))
        self.stim = Rectangle(width=abs(ax.vp(PULSE_START + PULSE_LEN, 0)[0] - ax.vp(PULSE_START, 0)[0]), height=0.2,
                              stroke_width=0, fill_color=STIM_COLOR, fill_opacity=1)
        self.stim.move_to(ax.vp(PULSE_START + PULSE_LEN / 2, -87))
        self.stim_label = Tex("stimulus", font_size=28, color=STIM_COLOR).next_to(ax.vp(0, -90), DOWN, buff=0.12, aligned_edge=LEFT)

    def _k_open(self):
        return k_level(self.tr, self.t.get_value())

    def _stream(self, x, y0, y1, color, level):
        n = 7
        dots = VGroup(*[Dot(radius=0.075, color=color) for _ in range(n)])
        clock = {"t": 0.0}

        def update(group, dt):
            clock["t"] += dt
            opacity = min(1.0, level() * 2)
            if opacity < 0.1:
                opacity = 0
            for i, d in enumerate(group):
                p = (clock["t"] * 0.9 + i / n) % 1
                d.move_to([x, y0 + (y1 - y0) * p, 0]).set_opacity(opacity)
        update(dots, 0)
        dots.add_updater(update)
        return dots

    def membrane(self):
        return VGroup(self.band, self.outside, self.inside, self.na_name, self.k_name, *self.na_labels.values(), *self.k_labels.values())

    def plot_frame(self):
        return VGroup(self.ax, self.guides, self.ticks, self.mv, self.time)

    def add_all(self, scene):
        scene.add(self.state_driver, self.membrane(), self.na_stream, self.k_stream, self.na_gate, self.k_gate,
                  self.plot_frame(), self.stim, self.stim_label, self.line, self.dot)


# ---------------------------------------------------------------------------
# The pump picture (shared by the two resting-potential slides)
# ---------------------------------------------------------------------------
MEM_Y = -0.35


def scatter(n, y0, y1, seed, x0=-4.9, x1=4.9, min_gap=0.42):
    """Well-separated random positions, so ions never sit on top of each other."""
    rng = np.random.default_rng(seed)
    pts = []
    while len(pts) < n:
        p = np.array([rng.uniform(x0, x1), rng.uniform(y0, y1), 0.0])
        if all(np.linalg.norm(p - q) > min_gap for q in pts) and not _reserved(p):
            pts.append(p)
    return pts


def ion(point, color):
    return Dot(point, radius=0.1, color=color)


def _reserved(p):
    """Space kept clear of ions: the pump and its label, and the K+ channel label."""
    x, y = p[0], p[1] - MEM_Y
    return ((-0.9 < x < 3.3 and -1.1 < y < 0) or (abs(x) < 0.9 and abs(y) < 1.2) or (-4.6 < x < -1.4 and -1.25 < y < 0))


def membrane_band():
    return Rectangle(width=11, height=0.5, stroke_width=0, fill_color=MEMBRANE_COLOR, fill_opacity=1).move_to([0, MEM_Y, 0])


def pump_shape():
    return RoundedRectangle(width=1.1, height=0.95, corner_radius=0.2, stroke_color=INK, stroke_width=3,
                            fill_color=GREY_E, fill_opacity=1).move_to([0, MEM_Y, 0])


# The pump swaps 3 Na+ out for 2 K+ in, for 3 cycles.
NA_OUT_START, K_OUT_START, NA_IN_START, K_IN_START = 12, 8, 12, 8
PUMP_CYCLES = 3


def pump_layout():
    """Start and end positions of every ion, computed from the pump's bookkeeping."""
    na_total = NA_OUT_START + NA_IN_START
    k_total = K_OUT_START + K_IN_START
    outs = scatter(na_total + k_total, MEM_Y + 0.55, 2.75, seed=4)
    ins = scatter(na_total + k_total, -3.75, MEM_Y - 0.55, seed=9)
    return outs, ins
