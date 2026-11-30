"""Assemble rendered slides into the presenter page and a stitched MP4."""
import json
import shutil
import subprocess
from pathlib import Path

from PIL import Image

from .check import extract_last_frame
from .render import is_stale, output_path

PLAYER = Path(__file__).parent / "player" / "index.html"
SIZE = {"draft": (854, 480, 15), "final": (1920, 1080, 60)}


def _source(workdir, slide, quality):
    return Path(workdir) / slide["image"] if slide.get("image") else output_path(workdir, slide, quality)


def _segment(src, slide, dest, quality):
    """Encode one slide at a shared size and rate so the concat can copy streams."""
    w, h, fps = SIZE[quality]
    fit = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black,fps={fps},format=yuv420p"
    hold = float(slide["hold"])
    if src.suffix == ".mp4":
        inputs, vf = ["-i", str(src)], f"{fit},tpad=stop_mode=clone:stop_duration={hold}"
    else:
        inputs, vf = ["-loop", "1", "-t", str(hold), "-i", str(src)], fit
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-an", str(dest)], check=True)


def build_deck(workdir, deck, quality="final"):
    workdir = Path(workdir)
    missing = [s["id"] for s in deck["slides"] if not _source(workdir, s, quality).exists()]
    if missing:
        raise SystemExit(f"Not rendered at {quality} quality: {', '.join(missing)}. Run: lecviz render {workdir} --quality {quality}")

    stale = [s["id"] for s in deck["slides"] if s.get("scene") and is_stale(workdir, s, quality)]
    if stale:
        raise SystemExit(f"Stale renders, scenes changed since: {', '.join(stale)}. Run: lecviz render {workdir} --quality {quality}")

    out = workdir / "deck"
    shutil.rmtree(out, ignore_errors=True)
    (out / "slides").mkdir(parents=True)
    (out / "thumbs").mkdir()
    segments = workdir / ".lecviz-tmp" / "segments"
    shutil.rmtree(segments, ignore_errors=True)
    segments.mkdir(parents=True)

    entries, concat = [], []
    for i, slide in enumerate(deck["slides"], 1):
        src = _source(workdir, slide, quality)
        stem = f"{i:02d}-{slide['id']}"
        shutil.copy(src, out / "slides" / f"{stem}{src.suffix}")
        thumb = out / "thumbs" / f"{stem}.jpg"
        if src.suffix == ".mp4":
            frame = segments / f"{stem}.png"
            extract_last_frame(src, frame)
        else:
            frame = src
        image = Image.open(frame).convert("RGB")
        image.thumbnail((480, 270))
        image.save(thumb, quality=85)
        segment = segments / f"{stem}.mp4"
        _segment(src, slide, segment, quality)
        concat.append(f"file '{segment.resolve()}'")
        entries.append({
            "id": slide["id"], "kind": slide["kind"], "title": slide.get("title", slide["id"]),
            "src": f"slides/{stem}{src.suffix}", "thumb": f"thumbs/{stem}.jpg", "notes": slide.get("notes", ""),
        })

    listing = segments / "concat.txt"
    listing.write_text("\n".join(concat) + "\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", "-movflags", "+faststart", str(out / "deck.mp4")], check=True)

    data = json.dumps({"title": deck.get("title", "Lecture"), "slides": entries}).replace("</", "<\\/")
    html = PLAYER.read_text().replace("/*DECK*/null", data)
    (out / "index.html").write_text(html)
    shutil.rmtree(segments, ignore_errors=True)
    return out
