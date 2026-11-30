#!/usr/bin/env bash
set -euo pipefail

# Run from the repository root with the usual paper dependencies installed.
template_dir="$(mktemp -d)"
trap 'rm -rf "$template_dir"' EXIT

curl --fail --silent --show-error --location --retry 2 --max-time 60 \
  https://hillside.net/plop/2015/ACM-single-column-plop-tex.zip \
  --output "$template_dir/template.zip"
(
  cd "$template_dir"
  sha256sum --check <<'CHECKSUM'
c97eeb6646c80ed1b2022b12d6702b729a53dc3c3c8d942b7618bf2a470fd1f7  template.zip
CHECKSUM
  unzip -j template.zip ACM-single-column-plop-tex/acmlarge.cls
)

# Keep the class's page bookkeeping and suppress a footnote with no rights text.
python3 - "$template_dir/acmlarge.cls" <<'PYCLASS'
import sys
from pathlib import Path

path = Path(sys.argv[1])
original = path.read_bytes()
footnote = rb"\let\thefootnote\relax\footnotetext{\@copyr}"
if original.count(footnote) != 1:
    raise SystemExit("Unexpected acmlarge rights hook")
path.write_bytes(
    original.replace(footnote, rb"\ifx\@copyr\@empty\else " + footnote + rb"\fi")
)
PYCLASS

rm -f assets/pdfs/circle3-paper-plop.pdf
TEXINPUTS="$template_dir:${TEXINPUTS:-}:" \
  python3 scripts/build-pdf.py scripts/plop.paper.config.yaml --plop-preview
pdfinfo -isodates assets/pdfs/circle3-paper-plop.pdf >/dev/null
