import json

import pymupdf
from pptx import Presentation

from lecviz.ingest import ingest


def test_pdf_gives_images_and_text(tmp_path):
    doc = pymupdf.open()
    doc.new_page().insert_text((50, 50), "Hello slide")
    doc.save(tmp_path / "in.pdf")
    slides, warning = ingest(tmp_path / "in.pdf", tmp_path / "out")
    assert warning is None
    assert "Hello slide" in slides[0]["text"]
    assert (tmp_path / "out" / "source" / slides[0]["image"]).exists()
    assert json.loads((tmp_path / "out/source/slides.json").read_text())["slides"][0]["n"] == 1


def test_pptx_keeps_speaker_notes(tmp_path, monkeypatch):
    monkeypatch.setattr("shutil.which", lambda _: None)
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = "Title text"
    slide.notes_slide.notes_text_frame.text = "Say this out loud"
    prs.save(tmp_path / "in.pptx")
    slides, warning = ingest(tmp_path / "in.pptx", tmp_path / "out")
    assert slides[0]["notes"] == "Say this out loud"
    assert "Title text" in slides[0]["text"]
    assert "LibreOffice" in warning
