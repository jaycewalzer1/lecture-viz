"""Extract page images, text, speaker notes and figures from a PDF or PPTX."""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import pymupdf

MIN_FIGURE_PX = 120  # smaller embedded images are usually logos and bullets


def _ingest_pdf(pdf, out, dpi=130):
    slides = []
    with pymupdf.open(pdf) as doc:
        for i, page in enumerate(doc, 1):
            image = f"slide-{i:03d}.png"
            page.get_pixmap(dpi=dpi).save(out / image)
            figures = []
            for k, info in enumerate(page.get_images(full=True), 1):
                data = doc.extract_image(info[0])
                if min(data["width"], data["height"]) < MIN_FIGURE_PX:
                    continue
                name = f"figures/slide-{i:03d}-{k}.{data['ext']}"
                (out / name).write_bytes(data["image"])
                figures.append(name)
            slides.append({"n": i, "image": image, "text": page.get_text().strip(), "notes": "", "figures": figures})
    return slides


def _pptx_contents(pptx, out):
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    slides = []
    for i, slide in enumerate(Presentation(pptx).slides, 1):
        text, figures = [], []
        k = 0

        def walk(shapes):
            nonlocal k
            for shape in shapes:
                if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
                    walk(shape.shapes)
                elif shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                    k += 1
                    name = f"figures/slide-{i:03d}-{k}.{shape.image.ext}"
                    (out / name).write_bytes(shape.image.blob)
                    figures.append(name)
                elif shape.has_text_frame and shape.text_frame.text.strip():
                    text.append(shape.text_frame.text.strip())

        walk(slide.shapes)
        notes = slide.notes_slide.notes_text_frame.text.strip() if slide.has_notes_slide else ""
        slides.append({"n": i, "image": None, "text": "\n".join(text), "notes": notes, "figures": figures})
    return slides


def _ingest_pptx(pptx, out):
    slides = _pptx_contents(pptx, out)
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return slides, "LibreOffice not found: extracted text, notes and pictures, but no slide images. Equations drawn as objects may be missing; export a PDF for full fidelity."
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", tmp, str(pptx)], check=True, capture_output=True)
        rendered = _ingest_pdf(next(Path(tmp).glob("*.pdf")), out)
    for slide, page in zip(slides, rendered):
        slide["image"] = page["image"]
        slide["text"] = slide["text"] or page["text"]
    return slides, None


def ingest(path, workdir):
    path, workdir = Path(path), Path(workdir)
    out = workdir / "source"
    (out / "figures").mkdir(parents=True, exist_ok=True)
    suffix = path.suffix.lower()
    warning = None
    if suffix == ".pdf":
        slides = _ingest_pdf(path, out)
    elif suffix == ".pptx":
        slides, warning = _ingest_pptx(path, out)
    else:
        raise SystemExit(f"Unsupported input {suffix}: export it to PDF first.")
    (out / "slides.json").write_text(json.dumps({"input": str(path.resolve()), "warning": warning, "slides": slides}, indent=2))
    return slides, warning
