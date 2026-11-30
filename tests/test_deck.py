import textwrap

import pytest

from lecviz import deck


def write(tmp_path, body):
    (tmp_path / "deck.yaml").write_text(textwrap.dedent(body))


def scene(tmp_path, name="s.py", cls="Foo"):
    (tmp_path / name).write_text(f"class {cls}:\n    pass\n")


def test_valid_deck_gets_default_holds(tmp_path):
    scene(tmp_path)
    write(tmp_path, """
        slides:
          - {id: a, kind: video, scene: "s.py:Foo"}
          - {id: b, kind: static, scene: "s.py:Foo", hold: 9}
    """)
    slides = deck.load(tmp_path)["slides"]
    assert slides[0]["hold"] == deck.DEFAULT_HOLD["video"]
    assert slides[1]["hold"] == 9


@pytest.mark.parametrize("slide, expected", [
    ('{id: A_b, kind: static, scene: "s.py:Foo"}', "id must be"),
    ('{id: a, kind: gif, scene: "s.py:Foo"}', "kind must be"),
    ('{id: a, kind: static}', "exactly one"),
    ('{id: a, kind: static, scene: "s.py:Foo", image: s.py}', "exactly one"),
    ('{id: a, kind: video, image: s.py}', "must be static"),
    ('{id: a, kind: video, scene: "s.py:Missing"}', "class Missing"),
    ('{id: a, kind: video, scene: "nope.py:Foo"}', "not found"),
    ('{id: a, kind: video, scene: "s.py"}', "scene must look like"),
])
def test_bad_slides_are_named(tmp_path, slide, expected):
    scene(tmp_path)
    write(tmp_path, f"slides:\n  - {slide}\n")
    with pytest.raises(deck.DeckError, match=expected):
        deck.load(tmp_path)


def test_duplicate_ids_rejected(tmp_path):
    scene(tmp_path)
    write(tmp_path, """
        slides:
          - {id: a, kind: static, scene: "s.py:Foo"}
          - {id: a, kind: static, scene: "s.py:Foo"}
    """)
    with pytest.raises(deck.DeckError, match="duplicate"):
        deck.load(tmp_path)


def test_uncovered_sources_respects_skips(tmp_path):
    (tmp_path / "source").mkdir()
    (tmp_path / "source" / "slides.json").write_text('{"slides": [{"n": 1}, {"n": 2}, {"n": 3}]}')
    d = {"slides": [{"source": [1]}], "skipped_sources": [3]}
    assert deck.uncovered_sources(d, tmp_path) == [2]
