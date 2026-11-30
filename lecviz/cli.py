"""lecviz: ingest slides, render a storyboard with Manim, check it, build the deck."""
import argparse
import shutil
import subprocess
import sys

from .deck import DeckError, load


def _ingest(args):
    from .ingest import ingest

    slides, warning = ingest(args.input, args.workdir)
    print(f"{len(slides)} slides extracted to {args.workdir}/source (index: slides.json)")
    if warning:
        print(f"WARNING: {warning}")


def _render(args):
    from .render import render_deck

    results = render_deck(args.workdir, load(args.workdir), args.quality, args.only, args.force, args.jobs)
    failed = {k: v[1] for k, v in results.items() if v[0] == "failed"}
    for sid, detail in failed.items():
        print(f"\n--- {sid} failed ---\n{detail}")
    return 1 if failed else 0


def _check(args):
    from .check import check_deck

    report = check_deck(args.workdir, load(args.workdir), args.quality, args.only, args.frames)
    problems = 0
    for slide in report["slides"]:
        length = f" {slide['duration']}s" if "duration" in slide else ""
        print(f"{slide['id']} [{slide['kind']}{length}] {slide.get('sheet', '')}")
        for problem in slide["problems"]:
            problems += 1
            print(f"  ! {problem}")
    if report["uncovered_sources"]:
        problems += 1
        print(f"! source slides not covered and not in skipped_sources: {report['uncovered_sources']}")
    print(f"{problems} problem(s). Report: {args.workdir}/qc/{args.quality}/report.json")
    return 1 if problems else 0


def _build(args):
    from .build import build_deck

    deck = load(args.workdir)
    out = build_deck(args.workdir, deck, args.quality)
    print(f"Presenter page: {out / 'index.html'}\nStitched video: {out / 'deck.mp4'}")
    added = [(s["id"], s["added"]) for s in deck["slides"] if s.get("added")]
    if added:
        print("Added beyond the source, for the lecturer to vet:")
        for sid, text in added:
            print(f"  {sid}: {text}")


def _doctor(args):
    missing = [tool for tool in ("ffmpeg", "ffprobe", "latex", "dvisvgm") if not shutil.which(tool)]
    print("Optional: soffice " + ("found" if shutil.which("soffice") else "missing (PPTX slide images need it; PDFs do not)"))
    if missing:
        print(f"Missing: {', '.join(missing)}. Run setup.sh.")
        return 1
    print("Toolchain OK")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="lecviz", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    defaults = argparse.ArgumentDefaultsHelpFormatter
    p = sub.add_parser("ingest", help="extract slide images, text, notes and figures")
    p.add_argument("input")
    p.add_argument("workdir")
    p.set_defaults(func=_ingest)

    p = sub.add_parser("render", help="render slides (unchanged ones are reused)", formatter_class=defaults)
    p.add_argument("workdir")
    p.add_argument("--quality", choices=["draft", "final"], default="draft")
    p.add_argument("--only", nargs="+", metavar="ID")
    p.add_argument("--force", action="store_true")
    p.add_argument("--jobs", type=int, default=4)
    p.set_defaults(func=_render)

    p = sub.add_parser("check", help="write frame sheets and report layout and coverage problems", formatter_class=defaults)
    p.add_argument("workdir")
    p.add_argument("--quality", choices=["draft", "final"], default="draft")
    p.add_argument("--only", nargs="+", metavar="ID")
    p.add_argument("--frames", type=int, default=6, help="frames per video sheet, including the last frame")
    p.set_defaults(func=_check)

    p = sub.add_parser("build", help="assemble the presenter page and stitched MP4", formatter_class=defaults)
    p.add_argument("workdir")
    p.add_argument("--quality", choices=["draft", "final"], default="final")
    p.set_defaults(func=_build)

    p = sub.add_parser("doctor", help="check the toolchain")
    p.set_defaults(func=_doctor)

    args = parser.parse_args(argv)
    try:
        return args.func(args) or 0
    except (DeckError, RuntimeError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
