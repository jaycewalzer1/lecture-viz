"""Render each slide with Manim, reusing anything whose inputs have not changed."""
import ast
import hashlib
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import style

QUALITY = {"draft": "l", "final": "h"}


def output_path(workdir, slide, quality):
    ext = "mp4" if slide["kind"] == "video" else "png"
    return Path(workdir) / "renders" / quality / f"{slide['id']}.{ext}"


def _local_imports(scene):
    """The scene file plus every module beside it that it imports, directly or not."""
    seen, stack = [], [scene]
    while stack:
        path = stack.pop()
        if path in seen or not path.exists():
            continue
        seen.append(path)
        try:
            tree = ast.parse(path.read_text())
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module] if isinstance(node, ast.ImportFrom) and node.module else []
            stack += [scene.parent / f"{name.split('.')[0]}.py" for name in names]
    return sorted(seen)


def _input_hash(workdir, slide, quality):
    file, _, cls = slide["scene"].partition(":")
    h = hashlib.sha256(f"{cls}|{slide['kind']}|{quality}".encode())
    for path in (*_local_imports(Path(workdir) / file), Path(style.__file__)):
        h.update(path.read_bytes())
    return h.hexdigest()


def is_stale(workdir, slide, quality):
    """True when a render exists but its scene changed since, e.g. after a failed re-render."""
    stamp = output_path(workdir, slide, quality).with_suffix(".hash")
    return not stamp.exists() or stamp.read_text() != _input_hash(workdir, slide, quality)


def render_slide(workdir, slide, quality, force=False):
    """Returns (status, detail), where status is rendered, cached, skipped or failed."""
    workdir = Path(workdir).resolve()
    if slide.get("image"):
        return "skipped", "uses a source image"
    out = output_path(workdir, slide, quality)
    stamp = out.with_suffix(".hash")
    digest = _input_hash(workdir, slide, quality)
    if not force and out.exists() and stamp.exists() and stamp.read_text() == digest:
        return "cached", str(out)

    file, _, cls = slide["scene"].partition(":")
    media = workdir / ".lecviz-tmp" / quality / slide["id"]
    shutil.rmtree(media, ignore_errors=True)
    media.mkdir(parents=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, LECVIZ_LINT=str(out.with_suffix(".lint.json")), COLUMNS="160")
    cmd = [sys.executable, "-m", "manim", "render", f"-q{QUALITY[quality]}", "--media_dir", str(media), "-v", "WARNING", "--progress_bar", "none"]
    if slide["kind"] == "static":
        cmd.append("-s")
    cmd += [str(workdir / file), cls]
    result = subprocess.run(cmd, cwd=workdir, env=env, capture_output=True, text=True)
    if result.returncode != 0:
        return "failed", "\n".join((result.stdout + result.stderr).strip().splitlines()[-25:])

    if slide["kind"] == "video":
        found = [p for p in media.rglob("*.mp4") if "partial_movie_files" not in p.parts]
    else:
        found = list((media / "images").rglob("*.png"))
    if not found:
        return "failed", "Manim exited cleanly but wrote no output. A video slide needs at least one animation or wait."
    shutil.move(str(max(found, key=lambda p: p.stat().st_mtime)), out)
    stamp.write_text(digest)
    shutil.rmtree(media, ignore_errors=True)
    return "rendered", str(out)


def render_deck(workdir, deck, quality="draft", only=None, force=False, jobs=4):
    slides = [s for s in deck["slides"] if not only or s["id"] in only]
    unknown = set(only or ()) - {s["id"] for s in deck["slides"]}
    if unknown:
        raise SystemExit(f"No such slide: {', '.join(sorted(unknown))}")
    results = {}

    def work(slide):
        results[slide["id"]] = render_slide(workdir, slide, quality, force)
        print(f"{results[slide['id']][0]:>8}  {slide['id']}", flush=True)

    with ThreadPoolExecutor(jobs) as pool:
        list(pool.map(work, slides))
    return results
