from common import *

N_PATCH = 16
PATCH_W = 0.8
AX_Y = -2.0
STEP = 0.65   # ms of model time for the wave to cross one patch


def fire_times():
    """Propagation rule: a resting patch beside an active one fires; a refractory patch cannot."""
    active_for, refractory_for = 1, 3
    state = [0] * N_PATCH    # 0 rest; >0 steps remaining active, then refractory
    fired = [None] * N_PATCH
    state[0] = active_for + refractory_for
    fired[0] = 0
    for step in range(1, N_PATCH + 2):
        new = state[:]
        for i in range(N_PATCH):
            if state[i] > 0:
                new[i] = state[i] - 1
            else:
                near = [j for j in (i - 1, i + 1) if 0 <= j < N_PATCH]
                if any(state[j] == refractory_for + 1 for j in near):   # neighbor actively firing
                    new[i] = active_for + refractory_for
                    if fired[i] is None:
                        fired[i] = step
        state = new
    return fired


class OneWay(SlideScene):
    def construct(self):
        title = self.slide_title("The refractory patch behind keeps it moving forward")
        self.add(title)
        sp = spike()
        fired = fire_times()
        assert fired == list(range(N_PATCH))   # the rule gives one pass, one way
        onset = sp.crossing()
        abs_end, rel_end = 6.5, 16.5  # from the refractory slide's sweep
        wave_t = ValueTracker(0)
        xs = [(i - (N_PATCH - 1) / 2) * PATCH_W for i in range(N_PATCH)]

        def since(i):
            return wave_t.get_value() - fired[i] * STEP

        def colour(i):
            s = since(i)
            if s < 0:
                return GREY_D
            if s < abs_end - onset - 2.6:
                return NA_COLOR
            if s < rel_end - onset:
                return ABS_COLOR if s < abs_end - onset else REL_COLOR
            return GREY_D

        patches = VGroup(*[Rectangle(width=PATCH_W - 0.05, height=0.8, stroke_width=0, fill_opacity=1, fill_color=GREY_D).move_to([x, AX_Y, 0]) for x in xs])
        patches.add_updater(lambda g: [p.set_fill(colour(i), 1) for i, p in enumerate(g)])
        axon_word = Tex(r"axon: signal travels $\rightarrow$", font_size=30, color=MUTED).next_to(patches, DOWN, buff=0.15).align_to(patches, LEFT)

        ax = voltage_axes(N_PATCH * PATCH_W, 3.6, 1.0)
        ax.move_to([0, 1.0, 0])
        x_left = xs[0] - PATCH_W / 2

        def profile():
            pts = []
            for x in np.linspace(x_left, -x_left, 260):
                # Voltage here = model spike, delayed by the time the wave takes to reach x.
                arrive = (x - xs[0]) / PATCH_W * STEP
                t = wave_t.get_value() - arrive + onset
                pts.append(ax.vp(0, sp.V(t) if t > 0 else REST)[1])
            line = VMobject(color=V_COLOR, stroke_width=4)
            line.set_points_as_corners([[x, y, 0] for x, y in zip(np.linspace(x_left, -x_left, 260), pts)])
            return line

        curve = always_redraw(profile)
        th = DashedLine([x_left, ax.vp(0, THRESHOLD)[1], 0], [-x_left, ax.vp(0, THRESHOLD)[1], 0], color=TH_COLOR, stroke_width=2, dash_length=0.1)
        rest = DashedLine([x_left, ax.vp(0, REST)[1], 0], [-x_left, ax.vp(0, REST)[1], 0], color=MUTED, stroke_width=2, dash_length=0.1)
        ticks = VGroup(MathTex("-55", font_size=26, color=TH_COLOR).next_to(th, LEFT, buff=0.08),
                       MathTex("-70", font_size=26, color=MUTED).next_to(rest, LEFT, buff=0.08),
                       MathTex("+30", font_size=26, color=MUTED).next_to([x_left, ax.vp(0, PEAK)[1], 0], LEFT, buff=0.08),
                       Tex("voltage along the axon (mV)", font_size=28, color=MUTED).move_to([x_left, 2.92, 0], aligned_edge=LEFT))
        keys = VGroup()
        for name, col in (("active", NA_COLOR), ("absolute refractory", ABS_COLOR), ("relative refractory", REL_COLOR), ("resting", GREY_D)):
            sw = Square(0.26, stroke_width=0, fill_color=col, fill_opacity=1)
            keys.add(VGroup(sw, Tex(name, font_size=28, color=MUTED).next_to(sw, RIGHT, buff=0.12)))
        keys.arrange(RIGHT, buff=0.5).to_edge(DOWN, buff=0.35).align_to(patches, RIGHT)
        self.add(patches, curve)
        self.play(FadeIn(VGroup(th, rest, ticks, axon_word, keys)), run_time=0.8)
        self.play(wave_t.animate.set_value(6 * STEP), run_time=5, rate_func=linear)
        # Pause on the mechanism: current spreads both ways, only the forward patch can answer.
        active = [i for i in range(N_PATCH) if colour(i) == NA_COLOR]
        y = AX_Y + 0.68
        mid = (xs[active[0]] + xs[active[-1]]) / 2
        next_x, prev_x = xs[active[-1] + 1], xs[active[0] - 1]
        ahead = Arrow([mid, y, 0], [next_x, y, 0], buff=0, color=GOOD, stroke_width=5, max_tip_length_to_length_ratio=0.2)
        behind = Arrow([mid, y, 0], [prev_x, y, 0], buff=0, color=GOOD, stroke_width=5, max_tip_length_to_length_ratio=0.2)
        ahead_word = Tex("depolarizes next patch", font_size=28, color=GOOD).next_to([next_x, y, 0], UP, buff=0.3, aligned_edge=LEFT).shift(LEFT * 0.2)
        behind_word = Tex("refractory: no response", font_size=28, color=ABS_COLOR).next_to([prev_x, y, 0], UP, buff=0.3).align_to(patches, LEFT)
        cross = Cross(Square(0.4).move_to([prev_x, y, 0]), stroke_width=5, stroke_color=TH_COLOR)
        self.play(GrowArrow(ahead), GrowArrow(behind), FadeIn(ahead_word), run_time=1)
        self.beat(0.8)
        self.play(Create(cross), FadeIn(behind_word), run_time=0.6)
        self.beat(2)
        self.play(FadeOut(ahead), FadeOut(behind), FadeOut(ahead_word), FadeOut(cross), FadeOut(behind_word), run_time=0.5)
        self.play(wave_t.animate.set_value((N_PATCH - 1) * STEP + 3.0), run_time=7, rate_func=linear)
        self.beat(1.5)
