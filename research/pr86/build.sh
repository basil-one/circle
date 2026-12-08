#!/usr/bin/env bash
set -euo pipefail
repo=$(realpath "$1")
study=$(realpath "$2")
edition=$3
standard=$4
variant=${5:-raw}
engine=${CIRCLE_PROBE_ENGINE:-lualatex}
engine_option=-lualatex
suffix=
if [[ $engine == pdflatex ]]; then
  engine_option=-pdf
  suffix=-pdftex
fi
work="$study/experiments/$edition-$standard-$variant$suffix"
mkdir -p "$work"
export BIBINPUTS="$repo/scripts/content${BIBINPUTS:+:$BIBINPUTS}:"
export BSTINPUTS="$repo/scripts/paper/third_party/acmart${BSTINPUTS:+:$BSTINPUTS}:"
version=2.0
if [[ $standard == ua-1 ]]; then version=1.7; fi
if [[ $standard == plain ]]; then
  cp "$study/source/$edition.tex" "$work/paper.tex"
else
  {
    printf '\\DocumentMetadata{lang=en,pdfversion=%s,pdfstandard=%s,tagging=on,tagging-setup={math/setup=mathml-SE}}\n' "$version" "$standard"
    cat "$study/source/$edition.tex"
  } >"$work/paper.tex"
fi
if [[ $edition == academic ]]; then
  cp "$study/source/HillsidePatch-doi.tex" "$work/"
  echo "dbe00fd48f565e70978e3b0a6c16445d6d569daaf374b14cc8e4bb7b87bf86cd  $work/HillsidePatch-doi.tex" | sha256sum -c
else
  ln -sfn "$repo/images" "$work/images"
fi
if [[ $variant != raw ]]; then
  python3 "$(dirname "$0")/refine.py" "$edition" "$variant" "$work/paper.tex"
fi
cd "$work"
export SOURCE_DATE_EPOCH=1796745600
latexmk -g "$engine_option" -interaction=nonstopmode -halt-on-error paper.tex >build.log 2>&1 || {
  tail -45 build.log
  exit 1
}
pdfinfo paper.pdf
