from manim import RIGHT, Square, Text

from lecviz.style import layout_problems


def test_clean_layout_passes():
    assert layout_problems([Text("a", font_size=40).shift(2 * RIGHT), Text("b", font_size=40)]) == []


def test_off_frame_text_flagged():
    t = Text("far away", font_size=40).move_to([20, 0, 0])
    assert any("off frame" in p for p in layout_problems([t]))


def test_overlap_flagged():
    assert any("overlap" in p for p in layout_problems([Text("same", font_size=40), Text("same", font_size=40)]))


def test_small_text_flagged():
    assert any("small text" in p for p in layout_problems([Text("tiny", font_size=12)]))


def test_invisible_and_non_text_ignored():
    hidden = Text("same", font_size=40).set_opacity(0)
    assert layout_problems([hidden, Text("same", font_size=40), Square()]) == []
