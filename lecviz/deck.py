"""Load and validate deck.yaml, the storyboard that maps source slides to output slides."""
import json
import re
from pathlib import Path

import yaml

KINDS = {"static", "video"}
DEFAULT_HOLD = {"static": 5.0, "video": 1.5}


class DeckError(Exception):
    pass


def load(workdir):
    workdir = Path(workdir)
    path = workdir / "deck.yaml"
    if not path.exists():
        raise DeckError(f"{path} does not exist")
    try:
        deck = yaml.safe_load(path.read_text()) or {}
    except yaml.YAMLError as error:
        raise DeckError(f"{path} is not valid YAML. Quote any text containing a colon.\n{error}")
    problems = validate(deck, workdir)
    if problems:
        raise DeckError("deck.yaml has problems:\n  " + "\n  ".join(problems))
    for slide in deck["slides"]:
        slide.setdefault("hold", DEFAULT_HOLD[slide["kind"]])
    return deck


def validate(deck, workdir):
    slides = deck.get("slides")
    if not slides:
        return ["no slides"]
    problems, seen = [], set()
    for i, slide in enumerate(slides, 1):
        sid = slide.get("id")
        label = sid or f"slide #{i}"
        if not sid or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", str(sid)):
            problems.append(f"{label}: id must be lowercase letters, digits and hyphens")
        if sid in seen:
            problems.append(f"{label}: duplicate id")
        seen.add(sid)
        kind = slide.get("kind")
        if kind not in KINDS:
            problems.append(f"{label}: kind must be static or video")
        if bool(slide.get("scene")) == bool(slide.get("image")):
            problems.append(f"{label}: set exactly one of scene or image")
        if slide.get("image"):
            if kind == "video":
                problems.append(f"{label}: an image slide must be static")
            if not (workdir / slide["image"]).exists():
                problems.append(f"{label}: image {slide['image']} not found")
        if slide.get("scene"):
            problems.extend(f"{label}: {p}" for p in _check_scene(slide["scene"], workdir))
    return problems


def _check_scene(scene, workdir):
    file, _, cls = str(scene).partition(":")
    if not cls:
        return ["scene must look like scenes/s01_title.py:ClassName"]
    path = workdir / file
    if not path.exists():
        return [f"scene file {file} not found"]
    if not re.search(rf"^class\s+{re.escape(cls)}\b", path.read_text(), re.M):
        return [f"class {cls} not found in {file}"]
    return []


def uncovered_sources(deck, workdir):
    """Source slide numbers no output slide claims; these need a deliberate decision."""
    index = Path(workdir) / "source" / "slides.json"
    if not index.exists():
        return []
    every = {s["n"] for s in json.loads(index.read_text())["slides"]}
    covered = {n for slide in deck["slides"] for n in slide.get("source", [])}
    skipped = set(deck.get("skipped_sources", []))
    return sorted(every - covered - skipped)
