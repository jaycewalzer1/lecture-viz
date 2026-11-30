from common import *


def f(x):
    return 0.5 * x ** 2


class UpdateRule(SlideScene):
    def construct(self):
        eta = 0.6
        axes = Axes(x_range=[-4, 4, 1], y_range=[0, 8, 2], x_length=7.4, y_length=5, tips=False, axis_config={"stroke_opacity": 0.5}).to_edge(LEFT, buff=0.4).shift(DOWN * 0.4)
        curve = axes.plot(f, x_range=[-4, 4], color=LOSS)
        title = self.slide_title("The update rule")
        rule = MathTex(r"x_{k+1}", "=", "x_k", "-", r"\eta", r"\nabla f(x_k)", font_size=54)
        rule.to_edge(RIGHT, buff=0.35).shift(UP * 1.5)
        rule[0].set_color(ITERATE); rule[2].set_color(ITERATE); rule[4].set_color(STEP); rule[5].set_color(GRADIENT)
        self.play(Write(title), Create(axes), Create(curve), run_time=1.5)

        x = 3.6
        dot = Dot(axes.c2p(x, f(x)), color=ITERATE, radius=0.09)
        self.play(FadeIn(dot, scale=2))
        self.play(Write(rule), run_time=1.5)
        step_note = VGroup(MathTex(r"\eta", "=", "0.6", font_size=44), MathTex(r"f(x) = \tfrac12 x^2", font_size=40, color=LOSS)).arrange(DOWN, buff=0.3, aligned_edge=LEFT).next_to(rule, DOWN, buff=0.6)
        step_note[0][0].set_color(STEP)
        self.play(FadeIn(step_note))
        self.beat(0.8)

        for k in range(5):
            slope = x
            # Fixed visual length, so steep tangents stay clear of the title.
            length = 0.9 / np.hypot(1, slope)
            tangent = Line(axes.c2p(x - length, f(x) - length * slope), axes.c2p(x + length, f(x) + length * slope), color=GRADIENT, stroke_width=4)
            run_time = 0.9 if k < 2 else 0.5
            self.play(Create(tangent), run_time=run_time * 0.6)
            x = x - eta * slope
            self.play(dot.animate.move_to(axes.c2p(x, f(x))), FadeOut(tangent), run_time=run_time)
        self.beat(2)
