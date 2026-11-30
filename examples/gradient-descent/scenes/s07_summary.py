from common import *


class Summary(SlideScene):
    def construct(self):
        rule = MathTex(r"x_{k+1}", "=", "x_k", "-", r"\eta", r"\nabla f(x_k)", font_size=72)
        rule[0].set_color(ITERATE); rule[2].set_color(ITERATE); rule[4].set_color(STEP); rule[5].set_color(GRADIENT)
        rule.shift(UP * 1.2)
        notes = VGroup(
            Tex("step against the gradient", color=GRADIENT, font_size=40),
            Tex("the step size trades speed for stability", color=STEP, font_size=40),
            Tex("convex and smooth gives an $O(1/k)$ rate", color=INK, font_size=40),
        ).arrange(DOWN, buff=0.35).next_to(rule, DOWN, buff=0.9)
        self.add(rule, notes)
