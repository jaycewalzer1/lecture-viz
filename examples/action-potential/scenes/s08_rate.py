from common import *

RATES = (("weak", 3, 0.2), ("medium", 6, 0.4), ("strong", 12, 0.6))   # name, spikes in the window, stimulus bar height
WINDOW = 240.0   # same axes in every row; stamped spikes are all the same model spike

class RateCode(SlideScene):
    def construct(self):
        title = self.slide_title("Stronger stimulus, more spikes")
        self.add(title)
        sp = spike()
        onset = PULSE_START
        ys = (1.55, -0.45, -2.45)
        rows = []
        for (name, n, bar_h), y in zip(RATES, ys):
            ax = voltage_axes(9.4, 1.65, WINDOW).move_to([0.55, y, 0])
            starts = [(i + 0.5) * WINDOW / n - 6 for i in range(n)]
            def volt(t, starts=starts):
                for s in starts:
                    if s <= t < s + sp.T - onset:
                        return sp.V(t - s + onset)
                return REST
            line = VMobject(color=V_COLOR, stroke_width=3)
            ts = np.arange(0, WINDOW, 0.25)
            line.set_points_as_corners([ax.vp(t, volt(t)) for t in ts])
            bar = Rectangle(width=1.1, height=bar_h, stroke_width=0, fill_color=STIM_COLOR, fill_opacity=1)
            bar.move_to([-6.2, y - 0.65 + bar_h / 2, 0])
            word = Tex(name, font_size=30, color=STIM_COLOR).move_to([-6.75, y + 0.15, 0], aligned_edge=LEFT)
            count = MathTex(str(n), font_size=44).move_to([6.35, y, 0])
            rows.append((ax, line, bar, word, count, n))
        sustained = Tex("sustained stimulus", font_size=28, color=STIM_COLOR).move_to([-6.75, 2.75, 0], aligned_edge=LEFT)
        self.add(sustained)
        heading = Tex("spikes", font_size=28, color=MUTED).move_to([6.35, 2.75, 0])
        self.play(*[FadeIn(r[0]) for r in rows], run_time=0.8)
        for ax, line, bar, word, count, n in rows:
            self.play(FadeIn(word), GrowFromEdge(bar, DOWN), run_time=0.7)
            self.play(Create(line), run_time=3.2, rate_func=linear)
            self.play(FadeIn(count), FadeIn(heading) if ax is rows[0][0] else Wait(0.01), run_time=0.5)
            self.beat(0.4)
        # Same height: a single line per row, at the +30 mV peak, all the way across.
        peaks = VGroup(*[level_line(r[0], PEAK, NA_COLOR) for r in rows])
        same = Tex("same height", font_size=34, color=NA_COLOR).move_to([-5.6, -3.65, 0])
        self.play(*[Create(p) for p in peaks], Write(same), run_time=1.3)
        self.beat(2)
