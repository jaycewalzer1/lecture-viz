from common import *

class Downstroke(SlideScene):
    def construct(self):
        tr = spike()
        tp = tr.t_peak()
        panel = ApPanel(self, tr, tp)
        title = self.slide_title(r"Na$^+$ shuts, K$^+$ flows out")
        self.add(title)
        panel.add_all(self)
        th_word = Tex("threshold", font_size=30, color=TH_COLOR).next_to(panel.ax.vp(tr.T, THRESHOLD), UP, buff=0.1, aligned_edge=RIGHT)
        peak = MathTex(r"\approx +30\,\mathrm{mV}", font_size=34).next_to(panel.ax.vp(tp, PEAK), RIGHT, buff=0.3).shift(UP * 0.22)
        self.add(th_word, peak)
        self.beat(1)
        t = panel.t
        t_rest = tr.t[np.argmax((tr.t > tp) & (tr.v < REST))]
        t_min = tr.t[np.argmin(tr.v)]
        self.play(t.animate.set_value(t_rest), run_time=7, rate_func=linear)
        self.play(FadeOut(peak), run_time=0.4)
        repol = Tex("repolarization", font_size=30, color=K_COLOR).next_to(panel.ax.vp(tr.crossing(-20) + 2.0, 0), RIGHT, buff=0.1)
        self.play(Write(repol), run_time=0.8)
        self.play(t.animate.set_value(t_min), run_time=1.2, rate_func=linear)
        hyper = Tex("hyperpolarization", font_size=30, color=K_COLOR).next_to(panel.ax.vp(t_min, tr.V(t_min)), DOWN, buff=0.08).shift(RIGHT * 1.6)
        self.play(Write(hyper), run_time=0.8)
        self.beat(0.8)
        self.play(t.animate.set_value(tr.T - 0.02), run_time=6, rate_func=linear)
        self.beat(2)
