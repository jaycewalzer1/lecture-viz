from common import *

STRENGTHS = (0.5, 0.8, 1.3, 2.0)   # multiples of the model's threshold pulse

class AllOrNone(SlideScene):
    def construct(self):
        title = self.slide_title("All or none")
        self.add(title)
        th = threshold_amp()
        T = 12.0
        w, gap, x0 = 2.75, 0.3, -5.05
        panels = []
        for i, s in enumerate(STRENGTHS):
            ax = voltage_axes(w, 3.9, T).move_to([x0 + w / 2 + i * (w + gap), 0.65, 0])
            tr = trace((pulse(s * th),), T)
            guides = VGroup(level_line(ax, THRESHOLD, TH_COLOR), level_line(ax, PEAK))
            full = abs(ax.vp(PULSE_START + PULSE_LEN, 0)[0] - ax.vp(PULSE_START, 0)[0])
            # Stimulus row: same pulse width, height proportional to strength.
            base = ax.vp(PULSE_START, -90)[0], -2.65
            bar = Rectangle(width=full, height=0.42 * s, stroke_width=0, fill_color=STIM_COLOR, fill_opacity=1)
            bar.move_to([base[0] + full / 2, base[1] + 0.21 * s, 0])
            panels.append((ax, tr, guides, bar))
        first = panels[0][0]
        ticks = VGroup(tick_label(first, PEAK, "+30"), tick_label(first, THRESHOLD, "-55", TH_COLOR), tick_label(first, REST, "-70"))
        stim_word = Tex("brief stimulus, height = strength", font_size=28, color=STIM_COLOR).move_to([0, -3.2, 0])
        self.play(*[FadeIn(VGroup(p[0], p[2])) for p in panels], FadeIn(ticks), FadeIn(stim_word), run_time=1)
        self.beat(0.6)
        for i, (ax, tr, _, bar) in enumerate(panels):
            verdict = "full spike" if tr.v.max() > THRESHOLD else "no spike"
            word = Tex(verdict, font_size=32, color=NA_COLOR if tr.v.max() > THRESHOLD else MUTED)
            word.next_to(ax, UP, buff=-0.05)
            self.play(GrowFromEdge(bar, DOWN), run_time=0.6)
            self.play(Create(trace_line(ax, tr, 0, T)), run_time=2, rate_func=linear)
            self.play(FadeIn(word), run_time=0.5)
            self.beat(0.6)
        self.beat(2)
