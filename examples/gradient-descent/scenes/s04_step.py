from common import *


def f(x):
    return x ** 2


class StepSize(SlideScene):
    def construct(self):
        cases = [(0.05, r"too small: $\times\, 0.9$", ALERT), (0.45, r"well chosen: $\times\, 0.1$", GOOD), (1.05, r"too large: $\times\, (-1.1)$", ALERT)]
        title = self.slide_title("Choosing the step size")
        self.play(Write(title), run_time=0.8)
        panels, dots = VGroup(), []
        for eta, name, color in cases:
            axes = Axes(x_range=[-3, 3, 1], y_range=[0, 9, 3], x_length=3.9, y_length=3.2, tips=False, axis_config={"stroke_opacity": 0.5})
            curve = axes.plot(f, x_range=[-3, 3], color=LOSS)
            head = VGroup(MathTex(rf"\eta = {eta}", color=STEP, font_size=38), Tex(name, color=color, font_size=32)).arrange(DOWN, buff=0.12).next_to(axes, UP, buff=0.15)
            panels.add(VGroup(axes, curve, head))
        panels.arrange(RIGHT, buff=0.4, aligned_edge=DOWN).shift(UP * 0.1)
        self.play(FadeIn(panels))

        for (eta, _, _), panel in zip(cases, panels):
            xs = [1.6]
            for _ in range(5 if eta > 1 else 8):
                xs.append((1 - 2 * eta) * xs[-1])
            points = [panel[0].c2p(x, f(x)) for x in xs]
            dot = Dot(points[0], color=ITERATE, radius=0.07)
            self.add(dot)
            dots.append((dot, points))
        for i in range(8):
            moves = []
            for dot, points in dots:
                if i + 1 < len(points):
                    moves.append(dot.animate.move_to(points[i + 1]))
                    self.add(Line(points[i], points[i + 1], color=ITERATE, stroke_width=2, stroke_opacity=0.6))
            self.play(*moves, run_time=0.55)
        self.beat(0.6)

        law = MathTex(r"f(x) = x^2:", r"\quad x_{k+1} = (1 - 2\eta)\, x_k", font_size=40).next_to(panels, DOWN, buff=0.35)
        factors = Tex(r"converges if and only if $|1 - 2\eta| < 1$, that is, $0 < \eta < 1$", color=MUTED, font_size=32).next_to(law, DOWN, buff=0.15)
        self.play(Write(law), run_time=1.2)
        self.play(FadeIn(factors))
        self.beat(2)
