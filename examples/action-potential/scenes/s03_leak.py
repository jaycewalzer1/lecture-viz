from common import *

CHANNELS = (-3.0, 3.0)
LEAKS = 3      # K+ ions that leave, in this cartoon

class PotassiumLeak(SlideScene):
    def construct(self):
        title = self.slide_title(r"K$^+$ leaks out, and the inside goes negative")
        band, pump = membrane_band(), pump_shape()
        outside = Tex("outside", font_size=32, color=MUTED).move_to([-6.05, 2.5, 0])
        inside = Tex("inside", font_size=32, color=MUTED).move_to([-6.05, -3.5, 0])

        # The end state of the pump slide, reached by the same bookkeeping.
        outs, ins = pump_layout()
        na_o = NA_OUT_START + 3 * PUMP_CYCLES
        k_o = K_OUT_START - 2 * PUMP_CYCLES
        na_i = NA_IN_START - 3 * PUMP_CYCLES
        k_i = K_IN_START + 2 * PUMP_CYCLES
        na_out = [ion(p, NA_COLOR) for p in outs[:NA_OUT_START]] + [ion(p, NA_COLOR) for p in outs[-(3 * PUMP_CYCLES):]]
        k_out = [ion(p, K_COLOR) for p in outs[NA_OUT_START:NA_OUT_START + k_o]]
        na_in = [ion(p, NA_COLOR) for p in ins[:na_i]]
        k_in = [ion(p, K_COLOR) for p in ins[NA_IN_START:NA_IN_START + K_IN_START]] + [ion(p, K_COLOR) for p in ins[-(2 * PUMP_CYCLES):]]
        assert (len(na_out), len(k_out), len(na_in), len(k_in)) == (na_o, k_o, na_i, k_i)
        self.add(title, band, pump, outside, inside, *na_out, *k_out, *na_in, *k_in)
        self.beat(0.6)

        # The meter: inside relative to outside.
        scale = NumberLine(x_range=[-80, 0, 80], length=4.6, rotation=PI / 2, include_ticks=False, color=MUTED).move_to([6.0, -0.5, 0])
        volts = ValueTracker(0)
        zero = MathTex("0", font_size=30, color=MUTED).next_to(scale.n2p(0), RIGHT, buff=0.2)
        minus = MathTex("-70", font_size=30, color=MUTED).next_to(scale.n2p(-70), RIGHT, buff=0.2)
        mark = Line(scale.n2p(-70) + LEFT * 0.1, scale.n2p(-70) + RIGHT * 0.1, color=MUTED, stroke_width=3)
        heading = Tex(r"inside vs.\\outside (mV)", font_size=26, color=MUTED).next_to(scale, UP, buff=0.2)
        pointer = always_redraw(lambda: Triangle(color=INK, fill_opacity=1).scale(0.13).rotate(-PI / 2).next_to(scale.n2p(volts.get_value()), LEFT, buff=0.05))
        self.play(FadeIn(VGroup(scale, zero, minus, mark, heading)), FadeIn(pointer), run_time=0.8)

        channels = VGroup(*[channel(x, MEM_Y, 0.8, K_COLOR).scale(0.8) for x in CHANNELS])
        label = Tex(r"open K$^+$ leak channels", font_size=30, color=K_COLOR).move_to([CHANNELS[0], MEM_Y - 0.92, 0])
        label.set_z_index(3)
        label_bg = BackgroundRectangle(label, color=BG, fill_opacity=1, buff=0.05)
        self.play(FadeIn(channels), FadeIn(label_bg), Write(label), run_time=1)
        self.beat(0.6)

        # Each K+ that leaves strands a negative charge inside and adds a positive charge outside.
        leaving = sorted(k_in, key=lambda d: min(abs(d.get_x() - x) + abs(d.get_y() - MEM_Y) for x in CHANNELS))[:LEAKS]
        slots = [np.array([-3.7, MEM_Y + 0.78, 0]), np.array([3.8, MEM_Y + 0.92, 0]), np.array([-2.3, MEM_Y + 1.2, 0])]
        for i, d in enumerate(leaving):
            x = CHANNELS[i % 2]
            target = volts.get_value() + REST / LEAKS
            plus = MathTex("+", font_size=40, color=K_COLOR).move_to([x + (-0.9 if i < 2 else 0.9), MEM_Y + 0.42, 0])
            neg = MathTex("-", font_size=40, color=INK).move_to([x + (-0.9 if i < 2 else 0.9), MEM_Y - 0.42, 0])
            self.play(d.animate.move_to([x, MEM_Y, 0]), run_time=0.8)
            self.play(d.animate.move_to(slots[i]), FadeIn(plus), FadeIn(neg), volts.animate.set_value(target), run_time=1.0)
            self.beat(0.2)
        result = MathTex(r"\approx -70\,\mathrm{mV}", font_size=40).next_to(scale, DOWN, buff=0.12).shift(LEFT * 0.1)
        self.play(Write(result), Flash(scale.n2p(-70), color=INK, line_length=0.15), run_time=1.2)
        self.beat(2)
