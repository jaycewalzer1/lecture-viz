from common import *

class TitleCard(SlideScene):
    def construct(self):
        title = Tex("The Action Potential", font_size=76).move_to(UP * 2.2)
        course = Tex("NEUR 2001", font_size=38, color=MUTED).next_to(title, UP, buff=0.3)
        sub = Tex(r"Lecture 4 \quad Cellular neuroscience", font_size=34, color=MUTED).next_to(title, DOWN, buff=0.35)
        tr = trace((pulse(1.3 * threshold_amp(), start=6.0),), 22.0)
        ax = voltage_axes(12.0, 3.9, tr.T).move_to(DOWN * 1.75)
        line = trace_line(ax, tr, 0, tr.T, stroke_width=5)
        self.add(course, title, sub, line)
