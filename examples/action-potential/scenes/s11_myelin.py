from common import *

X0, X1 = -6.0, 6.0
SEGMENTS = 6
JUMP_TIME = 0.9   # seconds per internode on screen
SPEED_RATIO = 6   # illustrative only: the lecture says "much faster", without a number
DECAY = 3.0       # internode decay length, arbitrary, for the sawtooth


class Saltatory(SlideScene):
    def construct(self):
        title = self.slide_title("Saltatory conduction: the signal jumps")
        self.add(title)
        length = X1 - X0
        y_top, y_bot = 1.7, -2.0

        # Unmyelinated axon: the wave crawls through every patch.
        bare = Rectangle(width=length, height=0.5, stroke_width=0, fill_color=GREY_D, fill_opacity=1).move_to([0, y_top, 0])
        bare_word = Tex("unmyelinated", font_size=32, color=MUTED).next_to(bare, UP, buff=0.14).align_to(bare, LEFT)

        # Myelinated axon: sheath segments with node gaps.
        nodes_x = np.linspace(X0, X1, SEGMENTS + 1)
        fibre = Rectangle(width=length, height=0.22, stroke_width=0, fill_color=GREY_D, fill_opacity=1).move_to([0, y_bot, 0])
        sheaths = VGroup(*[RoundedRectangle(width=nodes_x[i + 1] - nodes_x[i] - 0.34, height=0.72, corner_radius=0.2, stroke_width=0, fill_color=MYELIN_COLOR, fill_opacity=0.9)
                           .move_to([(nodes_x[i] + nodes_x[i + 1]) / 2, y_bot, 0]) for i in range(SEGMENTS)])
        nodes = VGroup(*[Rectangle(width=0.28, height=0.3, stroke_width=0, fill_color=GREY_C, fill_opacity=1).move_to([x, y_bot, 0]) for x in nodes_x])
        myelin_word = Tex("myelin insulates", font_size=30, color=MYELIN_COLOR).next_to(sheaths[0], DOWN, buff=0.14).align_to(sheaths[0], LEFT)
        node_word = Tex("node of Ranvier", font_size=30, color=NA_COLOR).next_to(sheaths[3], DOWN, buff=0.14).set_x(nodes_x[3])
        my_word = Tex("myelinated", font_size=32, color=MUTED).move_to([X0, y_bot + 1.95, 0], aligned_edge=LEFT)

        keys = VGroup()
        for name, col in (("active", NA_COLOR), ("refractory", REL_COLOR)):
            sw = Square(0.26, stroke_width=0, fill_color=col, fill_opacity=1)
            keys.add(VGroup(sw, Tex(name, font_size=28, color=MUTED).next_to(sw, RIGHT, buff=0.12)))
        keys.arrange(RIGHT, buff=0.5).move_to([4.4, -3.5, 0])
        self.add(keys)
        self.play(FadeIn(VGroup(bare, bare_word, fibre, sheaths, nodes, my_word, myelin_word, node_word)), run_time=1)
        self.beat(1)

        # Both start together.
        clock = ValueTracker(0)
        total = SEGMENTS * JUMP_TIME
        v_bare = length / total / SPEED_RATIO

        def bare_wave():
            head = X0 + v_bare * clock.get_value()
            w = max(0.02, head - X0)
            r = Rectangle(width=min(w, 0.6), height=0.5, stroke_width=0, fill_color=NA_COLOR, fill_opacity=1)
            return r.move_to([head - min(w, 0.6) / 2, y_top, 0])

        def trail():
            head = X0 + v_bare * clock.get_value()
            w = max(0.02, head - X0 - 0.6)
            return Rectangle(width=w, height=0.5, stroke_width=0, fill_color=REL_COLOR, fill_opacity=1).move_to([X0 + w / 2, y_top, 0]).set_opacity(1 if head - X0 > 0.62 else 0)

        self.add(always_redraw(trail), always_redraw(bare_wave))

        # Sawtooth: amplitude decays passively along the sheath, restored in full at each node.
        base_y = y_bot + 0.62
        height = 0.95
        pts_done = [np.array([X0, base_y, 0]), np.array([X0, base_y + height, 0])]
        saw_word = Tex("regenerates at each node", font_size=30, color=NA_COLOR).move_to([3.0, y_bot + 1.95, 0])
        nodes[0].set_fill(NA_COLOR)
        self.add(saw_word.set_opacity(0))
        for i in range(SEGMENTS):
            a, b = nodes_x[i], nodes_x[i + 1]
            xs = np.linspace(a, b, 24)
            seg = [np.array([x, base_y + height * np.exp(-(x - a) / DECAY), 0]) for x in xs]
            piece = VMobject(color=V_COLOR, stroke_width=4).set_points_as_corners(seg)
            jump = VMobject(color=V_COLOR, stroke_width=4).set_points_as_corners([seg[-1], np.array([b, base_y + height, 0])])
            self.play(Create(piece), clock.animate.set_value(clock.get_value() + JUMP_TIME * 0.2), run_time=JUMP_TIME * 0.2, rate_func=linear)
            anims = [Create(jump), nodes[i + 1].animate.set_fill(NA_COLOR), nodes[i].animate.set_fill(REL_COLOR),
                     clock.animate.set_value(clock.get_value() + JUMP_TIME * 0.8)]
            if i == 0:
                saw_word.set_opacity(1)
                anims.append(FadeIn(saw_word))
            self.play(*anims, run_time=JUMP_TIME * 0.8, rate_func=linear)   # the delay is regeneration at the node
        self.beat(1)
        marker = Tex("same time, much less distance", font_size=30, color=INK).next_to(bare, DOWN, buff=0.14).move_to([X0 + v_bare * clock.get_value() + 2.6, y_top - 0.5, 0])
        self.play(Write(marker), run_time=1)
        self.beat(2.5)
