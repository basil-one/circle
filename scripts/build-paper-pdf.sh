#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

paper_tools=$(realpath -m "${CIRCLE_PAPER_TOOLS:-${RUNNER_TEMP:-${XDG_CACHE_HOME:-$HOME/.cache}}/circle-paper-2026-12-08}")
bash scripts/paper/install_toolchain.sh "$paper_tools"
export PATH="$paper_tools/pandoc-3.1.11.1/bin:$paper_tools/texlive/bin/x86_64-linux:$paper_tools/verapdf:$PATH"
if [[ -n "${GITHUB_PATH:-}" ]]; then
  printf "%s\n" "$paper_tools/pandoc-3.1.11.1/bin" >> "$GITHUB_PATH"
fi
export TTFONTS="$paper_tools/fonts/usr/share/fonts/truetype/noto:$paper_tools/fonts/usr/share/fonts/truetype/dejavu:"
exec "$paper_tools/python/bin/python" -m scripts.paper.build "$@"
