from common import *

T = 24.0
CAP = 10.0   # strongest test pulse tried, in multiples of the resting threshold

class Refractory(SlideScene):
    def construct(self):
        title = self.slide_title("Refractory periods: the threshold recovers")
        self.add(title)
        th = threshold_amp()
        first = (pulse(1.3 * th),)
        ctrl = trace(first, T + 8)
        need_new = 0.3 * ctrl.g_na.max()

        def run(d, a):
            return trace(first + ((d, PULSE_LEN, a),), T + 8)

        def fires(d, a):
            tr = run(d, a)
            return tr.g_na[np.searchsorted(tr.t, d):].max() > need_new

        def needed(d):
            """Smallest test pulse that re-fires at delay d, or None if none up to CAP times threshold."""
            if not fires(d, CAP * th):
                return None
            lo, hi = 0.0, CAP * th
            for _ in range(9):
                a = (lo + hi) / 2
                lo, hi = (lo, a) if fires(d, a) else (a, hi)
            return hi / th

        # Only ask once the first spike's own Na+ surge has ended.
        delays = np.arange(4.5, T, 0.5)
        ratio = [(float(d), needed(float(d))) for d in delays]
        t_on = ctrl.crossing()
        t_abs = next(d for d, r in ratio if r is not None)
        t_rel = next(d for d, r in ratio if r is not None and r < 1.1)

        top = voltage_axes(10.6, 2.75, T).move_to([0.55, 1.45, 0])
        bot = Axes(x_range=[0, T, T], y_range=[0, CAP, CAP], x_length=10.6, y_length=2.1, tips=False,
                   axis_config={"include_ticks": False, "color": MUTED, "stroke_width": 2}).move_to([0.55, -2.15, 0])
        ticks = VGroup(tick_label(top, PEAK, "+30"), tick_label(top, THRESHOLD, "-55", TH_COLOR), tick_label(top, REST, "-70"))
        needed_label = Tex(r"stimulus\\strength", font_size=28, color=STIM_COLOR).next_to(bot, LEFT, buff=0.12)
        base_line = DashedLine(bot.c2p(0, 1), bot.c2p(T, 1), color=TH_COLOR, stroke_width=2, dash_length=0.1)
        base_label = MathTex(r"\text{resting threshold}", font_size=26, color=TH_COLOR).next_to(bot.c2p(T, 1), UP, buff=0.08, aligned_edge=RIGHT)
        th_line = level_line(top, THRESHOLD, TH_COLOR)
        line = trace_line(top, ctrl, 0, T)
        self.play(FadeIn(VGroup(top, ticks, th_line, bot, needed_label, base_line, base_label)), run_time=0.8)
        self.play(Create(line), run_time=2.5, rate_func=linear)
        self.beat(0.5)

        # Three real test pulses, each one simulated.
        def probe(d, s, color):
            tr = run(d, s * th)
            mask = tr.t >= d
            resp = VMobject(color=color, stroke_width=4).set_points_as_corners(
                [top.vp(t, v) for t, v in zip(tr.t[mask][::10], tr.v[mask][::10]) if t <= T])
            bar = Line(bot.c2p(d + PULSE_LEN / 2, 0), bot.c2p(d + PULSE_LEN / 2, min(s, CAP)), color=STIM_COLOR, stroke_width=8)
            return bar, resp

        d_abs = (t_on + t_abs) / 2 + 1.0
        d_rel = 10.0
        need_rel = dict(ratio)[d_rel]
        cases = [
            (d_abs, CAP, ABS_COLOR, r"no spike, even at $10\times$"),
            (d_rel, 1.0, REL_COLOR, "threshold stimulus: no spike"),
            (d_rel, need_rel * 1.1, NA_COLOR, "stronger stimulus: smaller spike"),
        ]
        for d, s, color, words in cases:
            bar, resp = probe(d, s, color)
            cap = Tex(words, font_size=30, color=color).move_to([3.0, 3.0, 0]).set_y(-0.4)
            self.play(GrowFromEdge(bar, DOWN), FadeIn(cap), run_time=0.7)
            self.play(Create(resp), run_time=1.5)
            self.beat(1.2)
            self.play(FadeOut(bar), FadeOut(resp), FadeOut(cap), run_time=0.5)

        # The sweep: required strength at every delay, drawn with its two bands.
        def band(a, b, ax_, y0, y1, color):
            p0, p1 = ax_.c2p(a, y0), ax_.c2p(b, y1)
            return Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], stroke_width=0, fill_color=color, fill_opacity=0.28).move_to((p0 + p1) / 2)

        abs_top = band(t_on, t_abs, top, 0, 130, ABS_COLOR)
        rel_top = band(t_abs, t_rel, top, 0, 130, REL_COLOR)
        abs_bot = band(t_on, t_abs, bot, 0, CAP, ABS_COLOR)
        rel_bot = band(t_abs, t_rel, bot, 0, CAP, REL_COLOR)
        finite = [(d, r) for d, r in ratio if r is not None]
        curve = VMobject(color=STIM_COLOR, stroke_width=5).set_points_smoothly([bot.c2p(d, min(r, CAP)) for d, r in finite])
        self.play(FadeIn(abs_top), FadeIn(abs_bot), run_time=0.8)
        abs_word = Tex("absolute", font_size=32, color=INK)
        abs_why = Tex(r"Na$^+$ channels\\inactivated", font_size=26, color=NA_COLOR)
        VGroup(abs_word, abs_why).arrange(DOWN, buff=0.12).move_to(abs_bot.get_center())
        self.play(Write(abs_word), Write(abs_why), run_time=1)
        self.beat(1)
        self.play(FadeIn(rel_top), FadeIn(rel_bot), run_time=0.8)
        rel_word = Tex("relative", font_size=32, color=INK)
        rel_why = Tex("stronger stimulus required", font_size=26, color=STIM_COLOR)
        VGroup(rel_word, rel_why).arrange(DOWN, buff=0.12).move_to(rel_bot.get_center() + UP * 0.45 + RIGHT * 0.45)
        self.play(Write(rel_word), Write(rel_why), Create(curve), run_time=2.5)
        self.beat(2)
