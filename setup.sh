#!/usr/bin/env bash
# Installs the toolchain and links the `lecviz` command and the Claude Code skill.
set -euo pipefail
cd "$(dirname "$0")"
REPO="$PWD"

command -v uv >/dev/null || { echo "uv is required: https://docs.astral.sh/uv/"; exit 1; }
command -v brew >/dev/null || { echo "Homebrew is required on macOS. On Linux, install cairo, pango, ffmpeg, texlive and dvisvgm with your package manager, then rerun."; }

if command -v brew >/dev/null; then
  brew list cairo pango pkg-config ffmpeg >/dev/null 2>&1 || brew install cairo pango pkg-config ffmpeg
  # Manim's MathTex needs latex and dvisvgm; texlive does not include dvisvgm. Neither needs sudo.
  command -v latex >/dev/null || brew install texlive
  command -v dvisvgm >/dev/null || brew install dvisvgm
fi

[ -d .venv ] || uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e '.[dev]'

mkdir -p "$HOME/.local/bin" "$HOME/.claude/skills"
ln -sf "$REPO/.venv/bin/lecviz" "$HOME/.local/bin/lecviz"
ln -sfn "$REPO/skill" "$HOME/.claude/skills/lecture-viz"
"$REPO/.venv/bin/lecviz" doctor
