# lecture-viz

Turns lecture slides into a 3Blue1Brown-style deck of video slides. Each slide is either a still image or a [Manim](https://www.manim.community) animation.

It's a repo and a Claude Code skill together:

- `lecviz/` is the deterministic tool: extraction, rendering, caching, QC, and assembly.
- `skill/` teaches Claude the judgment: what each slide should show, whether it should move, and how to review it.

## Setup

```bash
./setup.sh
```

This installs cairo, pango, ffmpeg and TeX Live with Homebrew, creates `.venv`, links `lecviz` into `~/.local/bin`, and links the skill to `~/.claude/skills/lecture-viz`.

## Use

In Claude Code:

> Turn lecture7.pdf into 3b1b-style video slides

Claude shows you a storyboard for approval, writes one Manim scene per slide, reviews frames, fact-checks the result against your slides, and renders the final deck.

## Output

```
lecture-viz-out/
  deck.yaml        the storyboard
  scenes/          one Manim scene per slide, yours to edit
  deck/
    index.html     presenter page
    slides/        one PNG or MP4 per slide
    deck.mp4       everything stitched together
```

Keep the `deck/` folder together when moving it. Slides are silent because the lecturer narrates.

Open `index.html` directly. If you host it, the server must support HTTP Range requests or skipping to the end of an animation won't work; `python -m http.server` doesn't support them.

### Presenter keys

| Key | Action |
|---|---|
| → / Space / click | Finish the running animation, then go to the next slide |
| ← | Previous slide, shown on its final frame |
| P | Pause |
| R | Replay |
| N | Speaker notes |
| G | Slide grid |
| F | Fullscreen |

## Input

PDF is the best input. PPTX works, and it brings speaker notes, but slide images require LibreOffice. Without it, export a PDF for equation-heavy decks. For Keynote or Google Slides, export a PDF.

## Example

`examples/gradient-descent/` has a sample lecture and a complete storyboard with scenes:

```bash
lecviz ingest examples/gradient-descent/lecture.pdf examples/gradient-descent
lecviz render examples/gradient-descent --quality final
lecviz build examples/gradient-descent
open examples/gradient-descent/deck/index.html
```

`examples/action-potential/` is a neuroscience lecture, produced by an agent working only from the skill. It's an unpolished first pass, and shows how the tool handles a lecture with little math.

## Tests

```bash
.venv/bin/python -m pytest
```
