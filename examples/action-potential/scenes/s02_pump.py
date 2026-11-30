from common import *

class PumpStacksIons(SlideScene):
    def construct(self):
        title = self.slide_title(r"The pump sorts the ions")
        band, pump = membrane_band(), pump_shape()
        pump_label = Tex(r"Na$^+$/K$^+$ pump", font_size=30).next_to(pump, RIGHT, buff=0.25).shift(DOWN * 0.72)
        outside = Tex("outside", font_size=32, color=MUTED).move_to([-6.05, 2.5, 0])
        inside = Tex("inside", font_size=32, color=MUTED).move_to([-6.05, -3.5, 0])
        na_key = na_tex("", 36).move_to([6.1, 0.6, 0])
        k_key = k_tex("", 36).next_to(na_key, DOWN, buff=0.25)
        na_key_dot = ion(na_key.get_left() + LEFT * 0.3, NA_COLOR)
        k_key_dot = ion(k_key.get_left() + LEFT * 0.3, K_COLOR)

        outs, ins = pump_layout()
        # Start mixed: the same counts on both sides.
        na_out = [ion(p, NA_COLOR) for p in outs[:NA_OUT_START]]
        k_out = [ion(p, K_COLOR) for p in outs[NA_OUT_START:NA_OUT_START + K_OUT_START]]
        free_out = outs[NA_OUT_START + K_OUT_START:]
        na_in = [ion(p, NA_COLOR) for p in ins[:NA_IN_START]]
        k_in = [ion(p, K_COLOR) for p in ins[NA_IN_START:NA_IN_START + K_IN_START]]
        free_in = ins[NA_IN_START + K_IN_START:]

        self.add(title)
        self.play(FadeIn(band), FadeIn(outside), FadeIn(inside), FadeIn(VGroup(na_key, k_key, na_key_dot, k_key_dot)),
                  *[FadeIn(d) for d in na_out + k_out + na_in + k_in], run_time=1.2)
        self.beat(1)
        self.play(FadeIn(pump, scale=0.7), Write(pump_label), run_time=1)
        self.beat(0.5)

        centre = pump.get_center()
        for _ in range(PUMP_CYCLES):
            leaving_na = [na_in.pop() for _ in range(3)]
            leaving_k = [k_out.pop() for _ in range(2)]
            self.play(*[d.animate.move_to(centre + (i - 1) * 0.25 * RIGHT + DOWN * 0.05) for i, d in enumerate(leaving_na)],
                      *[d.animate.move_to(centre + (i - 0.5) * 0.3 * RIGHT + UP * 0.28) for i, d in enumerate(leaving_k)],
                      run_time=0.9)
            self.play(*[d.animate.move_to(free_out.pop()) for d in leaving_na],
                      *[d.animate.move_to(free_in.pop()) for d in leaving_k],
                      pump.animate.set_stroke(GOOD), run_time=1.0)
            pump.set_stroke(INK)
            na_out += leaving_na
            k_in += leaving_k
        self.beat(0.5)
        high_na = Tex(r"Na$^+$ high outside", font_size=34, color=NA_COLOR).move_to([-5.0, 3.0, 0])
        high_k = Tex(r"K$^+$ high inside", font_size=34, color=K_COLOR).move_to([5.0, -3.4, 0])
        self.play(Write(high_na), Write(high_k), run_time=1.2)
        self.beat(1.5)
