#!/usr/bin/env bash
set -euo pipefail

if [[ "${1:-}" == --install-deps ]]; then
  sudo apt-get update
  sudo apt-get install -y \
    pandoc latexmk texlive-xetex texlive-latex-recommended texlive-latex-extra \
    texlive-fonts-recommended texlive-fonts-extra \
    fontconfig fonts-noto-core fonts-noto-ui-core poppler-utils
fi

result=0
for edition in author academic; do
  pdf="assets/pdfs/circle3-paper-${edition}.pdf"
  echo "Building the ${edition} edition."
  rm -f "$pdf"
  if ! python3 scripts/build-pdf.py scripts/plop.paper.config.yaml --edition "$edition" ||
    ! test -s "$pdf" || ! pdfinfo -isodates "$pdf" >/dev/null; then
    echo "::error::The ${edition} edition failed to build a readable PDF."
    result=1
  fi
done
exit "$result"
