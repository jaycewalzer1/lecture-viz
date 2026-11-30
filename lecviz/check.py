"""QC sheets of sampled frames, plus the layout, coverage and duration report."""
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

from .deck import uncovered_sources
from .render import is_stale, output_path

DEFAULT_FRAMES = 6
THUMB = (640, 360)


def probe_duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def extract_frame(video, t, dest):
    Path(dest).unlink(missing_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1", str(dest)], check=True)
    # ffmpeg exits cleanly and writes nothing when the seek lands past the last decodable frame.
    if not Path(dest).exists():
        raise RuntimeError(f"no frame at t={t:.3f} in {video}")


def extract_last_frame(video, dest):
    """The frame the player holds on screen while the lecturer talks."""
    Path(dest).unlink(missing_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-1", "-i", str(video), "-update", "1", str(dest)], check=True)
    if not Path(dest).exists():
        raise RuntimeError(f"could not read the last frame of {video}")


def _sheet(video, duration, dest, frames):
    # Evenly spaced samples, then the true last frame.
    times = [duration * i / (frames - 1) for i in range(frames - 1)]
    columns = 3
    rows = -(-frames // columns)
    sheet = Image.new("RGB", (columns * THUMB[0], rows * THUMB[1]), "#222222")
    tmp = dest.with_suffix(".frame.png")
    for i in range(frames):
        if i < frames - 1:
            extract_frame(video, times[i], tmp)
        else:
            extract_last_frame(video, tmp)
        label = f"t={times[i]:.1f}s" if i < frames - 1 else f"last frame, t={duration:.1f}s"
        frame = Image.open(tmp).convert("RGB").resize(THUMB)
        ImageDraw.Draw(frame).text((8, 8), label, fill="#FFFF00")
        sheet.paste(frame, ((i % columns) * THUMB[0], (i // columns) * THUMB[1]))
    tmp.unlink()
    sheet.save(dest)


def check_deck(workdir, deck, quality="draft", only=None, frames=DEFAULT_FRAMES):
    workdir = Path(workdir)
    qc = workdir / "qc" / quality
    qc.mkdir(parents=True, exist_ok=True)
    report = {"slides": [], "uncovered_sources": uncovered_sources(deck, workdir)}
    for slide in deck["slides"]:
        if only and slide["id"] not in only:
            continue
        entry = {"id": slide["id"], "kind": slide["kind"], "problems": []}
        if slide.get("image"):
            entry["sheet"] = str(workdir / slide["image"])
        else:
            out = output_path(workdir, slide, quality)
            if not out.exists():
                entry["problems"].append("not rendered")
            else:
                if is_stale(workdir, slide, quality):
                    entry["problems"].append("stale: scene changed since this render, so re-render it")
                if slide["kind"] == "video":
                    duration = probe_duration(out)
                    entry["duration"] = round(duration, 1)
                    sheet = qc / f"{slide['id']}.png"
                    _sheet(out, duration, sheet, max(2, frames))
                    entry["sheet"] = str(sheet)
                else:
                    entry["sheet"] = str(out)
                lint = out.with_suffix(".lint.json")
                if lint.exists():
                    entry["problems"] += [f"{p['problem']} (after animation {p['after_animation']})" for p in json.loads(lint.read_text())]
        report["slides"].append(entry)
    (qc / "report.json").write_text(json.dumps(report, indent=2))
    return report
