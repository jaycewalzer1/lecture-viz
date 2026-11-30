from common import *


def f(x, y):
    return 0.5 * x ** 2 + 2 * y ** 2


def grad(x, y):
    return np.array([x, 4 * y])


class WhichWayIsDown(SlideScene):
    def construct(self):
        plane = NumberPlane(x_range=[-5, 5], y_range=[-3, 3], x_length=9, y_length=5.4, background_line_style={"stroke_opacity": 0.15}, axis_config={"stroke_opacity": 0.3}).to_edge(LEFT, buff=0.3).shift(DOWN * 0.3)
        level = lambda c: plane.plot_parametric_curve(lambda t: [np.sqrt(2 * c) * np.cos(t), np.sqrt(c / 2) * np.sin(t), 0], t_range=[0, TAU], color=LOSS, stroke_width=2)
        point = np.array([2.6, 1.2])
        here = f(*point)
        rings = VGroup(*[level(c) for c in (0.5, 1.5, 3.2, here)])
        rings[2].set_stroke(width=4)
        title = self.slide_title("Which way is down?")
        self.play(Write(title), run_time=0.8)
        self.play(FadeIn(plane), LaggedStart(*[Create(r) for r in rings], lag_ratio=0.2), run_time=2)

        caption = Tex("level sets of $f$", color=LOSS, font_size=36).to_edge(RIGHT, buff=0.9).shift(UP * 1.6)
        self.play(FadeIn(caption))
        dot = Dot(plane.c2p(*point), color=ITERATE, radius=0.09)
        self.play(FadeIn(dot, scale=2))
        self.beat(0.5)

        tip = point + 0.3 * grad(*point)
        up = Arrow(plane.c2p(*point), plane.c2p(*tip), color=GRADIENT, buff=0, stroke_width=6)
        up_label = MathTex(r"\nabla f", color=GRADIENT, font_size=44).to_edge(RIGHT, buff=2.2).shift(UP * 0.5)
        up_note = Tex("steepest ascent", color=GRADIENT, font_size=32).next_to(up_label, DOWN, buff=0.15)
        self.play(GrowArrow(up), FadeIn(up_label), FadeIn(up_note))

        # A tangent to the level set at the point, to show the right angle.
        tangent_dir = np.array([-grad(*point)[1], grad(*point)[0]])
        tangent_dir = tangent_dir / np.linalg.norm(tangent_dir)
        tangent = Line(plane.c2p(*(point - tangent_dir)), plane.c2p(*(point + tangent_dir)), color=WHITE, stroke_width=2)
        right_angle = RightAngle(tangent, up, length=0.22, quadrant=(1, 1), color=WHITE)
        perp = Tex(r"perpendicular to\\the level set", font_size=32, color=MUTED).next_to(up_note, DOWN, buff=0.45)
        self.play(Create(tangent), Create(right_angle), FadeIn(perp))
        self.beat(1)

        tip_down = point - 0.3 * grad(*point)
        down = Arrow(plane.c2p(*point), plane.c2p(*tip_down), color=GRADIENT, buff=0, stroke_width=6)
        down_label = MathTex(r"-\nabla f", color=GRADIENT, font_size=44).move_to(up_label)
        down_note = Tex("steepest descent", color=GRADIENT, font_size=32).next_to(down_label, DOWN, buff=0.15)
        self.play(FadeOut(tangent), FadeOut(right_angle), FadeOut(perp))
        self.play(Transform(up, down), TransformMatchingTex(up_label, down_label), Transform(up_note, down_note), run_time=1.2)
        self.beat(2)
