from common import *


class TitleCard(SlideScene):
    def construct(self):
        rings = VGroup(*[Ellipse(width=1.4 * k, height=0.8 * k, color=LOSS, stroke_width=2, stroke_opacity=1 - 0.1 * k) for k in range(1, 7)])
        rings.shift(DOWN * 1.1)
        dot = Dot(rings[0].get_center(), color=ITERATE, radius=0.09)
        title = Tex("Gradient Descent", font_size=84).to_edge(UP, buff=1.0)
        course = Tex("CS 4641, Lecture 7", color=MUTED, font_size=36).next_to(title, DOWN, buff=0.3)
        self.add(rings, dot, title, course)
