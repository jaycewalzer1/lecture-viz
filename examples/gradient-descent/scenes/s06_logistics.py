from common import *


class Logistics(SlideScene):
    def construct(self):
        items = VGroup(
            Tex("Homework 3 is due Friday at 11:59 pm", font_size=44),
            Tex("Office hours: Tuesday 2-4 pm, Klaus 1116", font_size=44),
            Tex("Midterm covers lectures 1-8", font_size=44),
        ).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.add(self.slide_title("Logistics"), items)
