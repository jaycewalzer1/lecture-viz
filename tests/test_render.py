from lecviz.render import _input_hash, is_stale, output_path


def test_edit_after_render_is_stale(tmp_path):
    scene = tmp_path / "s.py"
    scene.write_text("class Foo: pass\n")
    slide = {"id": "a", "kind": "video", "scene": "s.py:Foo"}
    out = output_path(tmp_path, slide, "draft")
    out.parent.mkdir(parents=True)
    assert is_stale(tmp_path, slide, "draft")
    out.with_suffix(".hash").write_text(_input_hash(tmp_path, slide, "draft"))
    assert not is_stale(tmp_path, slide, "draft")
    scene.write_text("class Foo: x = 1\n")
    assert is_stale(tmp_path, slide, "draft")


def test_helper_module_only_affects_slides_that_import_it(tmp_path):
    (tmp_path / "model.py").write_text("X = 1\n")
    (tmp_path / "a.py").write_text("from model import *\nclass A: pass\n")
    (tmp_path / "b.py").write_text("class B: pass\n")
    a, b = ({"id": n, "kind": "video", "scene": f"{n}.py:{n.upper()}"} for n in "ab")
    before = _input_hash(tmp_path, a, "draft"), _input_hash(tmp_path, b, "draft")
    (tmp_path / "model.py").write_text("X = 2\n")
    assert _input_hash(tmp_path, a, "draft") != before[0]
    assert _input_hash(tmp_path, b, "draft") == before[1]
