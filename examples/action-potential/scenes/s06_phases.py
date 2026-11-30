from common import *

class PhaseMap(SlideScene):
    def construct(self):
        start = 4.5   # more lead-in than the other slides, to leave room for the label
        tr = trace((pulse(1.3 * threshold_amp(), start=start),), 22.0)
        ax = voltage_axes(11.6, 5.9, tr.T).move_to([0.4, -0.45, 0])
        t_c, t_p = tr.crossing(), tr.t_peak()
        t_min = float(tr.t[np.argmin(tr.v)])
        guides = VGroup(level_line(ax, PEAK), level_line(ax, REST), level_line(ax, THRESHOLD, TH_COLOR))
        ticks = VGroup(tick_label(ax, PEAK, "+30"), tick_label(ax, REST, "-70"), tick_label(ax, THRESHOLD, "-55", TH_COLOR))
        mv = Tex("mV", font_size=28, color=MUTED).next_to(ax.vp(0, 40), UP, buff=0.1)
        tm = Tex("time", font_size=28, color=MUTED).next_to(ax.vp(tr.T, -90), DOWN, buff=0.12, aligned_edge=RIGHT)
        segments = VGroup(
            trace_line(ax, tr, 0, start, MUTED),
            trace_line(ax, tr, start, t_c, STIM_COLOR, 6),
            trace_line(ax, tr, t_c, t_p, NA_COLOR, 6),
            trace_line(ax, tr, t_p, t_min, K_COLOR, 6),
            trace_line(ax, tr, t_min, tr.T, K_COLOR, 5),
        )
        rise_label = Tex(r"Na$^+$ rushes in", font_size=32, color=NA_COLOR)
        rise_label.next_to(ax.vp(tr.crossing(-5), -5), LEFT, buff=0.2)
        stim_label = Tex(r"stimulus", font_size=32, color=STIM_COLOR).next_to(ax.vp(start, REST), DOWN, buff=0.15)
        tf = float(tr.t[np.argmax((tr.t > t_p) & (tr.v < -5))])
        fall_label = Tex(r"K$^+$ flows out", font_size=32, color=K_COLOR).next_to(ax.vp(tf, -5), RIGHT, buff=0.25)
        inact_label = Tex(r"Na$^+$ inactivates", font_size=32, color=NA_COLOR).next_to(fall_label, UP, buff=0.14, aligned_edge=LEFT)
        th_label = Tex("threshold", font_size=30, color=TH_COLOR).next_to(ax.vp(tr.T, THRESHOLD), UP, buff=0.1, aligned_edge=RIGHT)
        hyper = Tex("hyperpolarization", font_size=32, color=K_COLOR).next_to(ax.vp(t_min + 3.5, -80), DOWN, buff=0.1)
        title = self.slide_title("The whole spike")
        self.add(title, ax, guides, ticks, mv, tm, segments, rise_label, stim_label, fall_label, inact_label, th_label, hyper)
