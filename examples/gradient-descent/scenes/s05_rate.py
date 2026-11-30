from common import *


class ConvergenceRate(SlideScene):
    def construct(self):
        # f(x, y) = (x^2 + 10 y^2) / 2 is convex and L-smooth with L = 10; run GD with eta = 1/L.
        L, eta = 10, 0.1
        x = np.array([4.0, 1.0])
        start_dist2 = float(x @ x)
        gaps = []
        for k in range(1, 41):
            x = x - eta * np.array([x[0], 10 * x[1]])
            gaps.append(0.5 * (x[0] ** 2 + 10 * x[1] ** 2))
        bound = lambda k: start_dist2 / (2 * eta * k)

        title = self.slide_title("A worst-case guarantee")
        axes = Axes(x_range=[0, 40, 10], y_range=[0, 20, 5], x_length=8, y_length=4.8, tips=False, axis_config={"stroke_opacity": 0.6}).to_edge(LEFT, buff=0.8).shift(DOWN * 0.5)
        k_label = MathTex("k", font_size=38).next_to(axes.x_axis, RIGHT, buff=0.15)
        gap_label = MathTex(r"f(x_k) - f^*", font_size=36).next_to(axes.y_axis, UP, buff=0.25).shift(RIGHT * 0.6)
        ticks = VGroup(*[MathTex(str(v), font_size=26, color=MUTED).next_to(axes.c2p(v, 0), DOWN, buff=0.12) for v in (10, 20, 30, 40)],
                       *[MathTex(str(v), font_size=26, color=MUTED).next_to(axes.c2p(0, v), LEFT, buff=0.12) for v in (5, 10, 15, 20)])
        self.play(Write(title), Create(axes), FadeIn(k_label), FadeIn(gap_label), FadeIn(ticks), run_time=1.3)

        theorem = MathTex(r"f(x_k) - f^* \le \frac{\|x_0 - x^*\|^2}{2\eta k}", color=STEP, font_size=38).to_edge(RIGHT, buff=0.3).shift(UP * 2.1)
        assumptions = Tex(r"$f$ convex and $L$-smooth, $\eta \le 1/L$", color=MUTED, font_size=30).next_to(theorem, DOWN, buff=0.2)
        bound_curve = axes.plot(bound, x_range=[start_dist2 / (2 * eta * 20), 40], color=STEP)
        self.play(Write(theorem), FadeIn(assumptions), run_time=1.2)
        self.play(Create(bound_curve), run_time=1.5)
        rate = Tex("an $O(1/k)$ ceiling", color=STEP, font_size=34).next_to(assumptions, DOWN, buff=0.25)
        self.play(FadeIn(rate))
        self.beat(1)

        dots = VGroup(*[Dot(axes.c2p(k, g), radius=0.045, color=ITERATE) for k, g in enumerate(gaps, 1)])
        self.play(LaggedStart(*[FadeIn(d, scale=2) for d in dots], lag_ratio=0.12), run_time=3)
        example = Tex(r"one run: $f = \tfrac12(x^2 + 10y^2)$", color=ITERATE, font_size=32).next_to(rate, DOWN, buff=0.45)
        below = Tex("stays under the ceiling", color=ITERATE, font_size=32).next_to(example, DOWN, buff=0.15)
        self.play(FadeIn(example), FadeIn(below))
        assert all(g <= bound(k) for k, g in enumerate(gaps, 1))
        self.beat(2)
