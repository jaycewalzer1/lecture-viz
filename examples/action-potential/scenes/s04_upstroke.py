from common import *

class Upstroke(SlideScene):
    def construct(self):
        tr = spike()
        panel = ApPanel(self, tr, 0)
        title = self.slide_title(r"Past threshold, Na$^+$ rushes in")
        self.add(title)
        panel.add_all(self)
        self.remove(panel.stim, panel.stim_label)
        self.beat(1.5)
        t = panel.t
        self.play(t.animate.set_value(PULSE_START), run_time=1, rate_func=linear)
        self.play(FadeIn(panel.stim), Write(panel.stim_label), run_time=0.8)
        t_c = tr.crossing()
        self.play(t.animate.set_value(t_c), run_time=3.5, rate_func=linear)
        th_word = Tex("threshold", font_size=30, color=TH_COLOR).next_to(panel.ax.vp(tr.T, THRESHOLD), UP, buff=0.1, aligned_edge=RIGHT)
        self.play(Write(th_word), Flash(panel.ax.vp(t_c, tr.V(t_c)), color=TH_COLOR, line_length=0.18), run_time=1)
        self.beat(1)
        self.play(t.animate.set_value(tr.t_peak()), run_time=7, rate_func=linear)
        peak = MathTex(r"\approx +30\,\mathrm{mV}", font_size=34).next_to(panel.ax.vp(tr.t_peak(), PEAK), RIGHT, buff=0.3).shift(UP * 0.22)
        self.play(Write(peak), run_time=1)
        self.beat(2)
