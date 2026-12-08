#!/usr/bin/env bash
# Isolated PR #86 discovery reproduction. Run on disposable Linux CI.
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
study=$(realpath -m "$1")
kit=$(cd "$(dirname "$0")" && pwd)
tools="$study/tools"
ctan=https://ctan.math.illinois.edu/systems/texlive/tlnet
mkdir -p "$study/source" "$study/results" "$tools"
exec > >(tee "$study/results/reproduction.log") 2>&1
stage=bootstrap
trap 'status=$?; echo "::error title=Discovery $stage::Command at line $LINENO exited with status $status"; exit "$status"' ERR

stage=system-packages
sudo apt-get update -qq
sudo apt-get install -y --no-install-recommends fontconfig fonts-noto-core fonts-dejavu-core poppler-utils default-jre-headless
stage=pandoc
curl -fsSL --retry 3 https://github.com/jgm/pandoc/releases/download/3.1.11.1/pandoc-3.1.11.1-linux-amd64.tar.gz |
  tar -xz -C "$tools"
export PATH="$tools/pandoc-3.1.11.1/bin:$PATH"
stage=texlive-bootstrap
curl -fsSL --retry 3 "$ctan/install-tl-unx.tar.gz" -o "$tools/install-tl.tar.gz"
tar -xzf "$tools/install-tl.tar.gz" -C "$tools"
cat >"$tools/texlive.profile" <<EOF
selected_scheme scheme-basic
TEXDIR $tools/texlive
TEXMFLOCAL $tools/texlive/texmf-local
TEXMFSYSCONFIG $tools/texlive/texmf-config
TEXMFSYSVAR $tools/texlive/texmf-var
TEXMFCONFIG $tools/texlive/user-config
TEXMFHOME $tools/texlive/user-tree
TEXMFVAR $tools/texlive/user-var
instopt_adjustpath 0
tlpdbopt_install_docfiles 0
tlpdbopt_install_srcfiles 0
EOF
installer=$(find "$tools" -maxdepth 2 -type f -name install-tl -print -quit)
TEXLIVE_DOWNLOADER=curl perl "$installer" -profile "$tools/texlive.profile" -repository "$ctan"
export PATH="$tools/texlive/bin/x86_64-linux:$PATH"
stage=texlive-packages
TEXLIVE_DOWNLOADER=curl tlmgr --repository "$ctan" install   collection-latexrecommended collection-luatex collection-latexextra latex-lab tagpdf pdfmanagement latexmk   acmart libertinus libertinus-fonts libertinus-otf libertine inconsolata newtx cmap   xkeyval xstring totpages booktabs caption comment environ etoolbox fancyhdr float footmisc   hyperref hyperxmp iftex microtype ncctools natbib setspace textcase xcolor geometry enumitem   needspace parskip pgf fontspec unicode-math luaotfload framed zref preprint pbalance
lualatex --version | head -1
pandoc --version | head -1

stage=verapdf-install
curl -fsSL --retry 3 https://software.verapdf.org/releases/verapdf-installer.zip -o "$tools/verapdf.zip"
echo "04415ef3f149526a3048b9889723e81320ddf013bd891bcc7f0f297f3eadcc23  $tools/verapdf.zip" | sha256sum -c
unzip -q "$tools/verapdf.zip" -d "$tools"
(
  cd "$tools/verapdf-greenfield-1.30.4"
  printf '1\n%s\nO\n1\nN\nY\nN\nN\n1\n1\n1\n' "$tools/verapdf" | sh ./verapdf-install -console
)
"$tools/verapdf/verapdf" --version

stage=manuscript-export
curl -fsSL --retry 3 'https://drive.google.com/uc?export=download&id=1ls79MMzcZ3EULI17f96lzDiTT3WzuPjS' \
  -o "$study/source/HillsidePatch-doi.tex"
python3 "$kit/export_tex.py" "$repo" "$study/source"
for spec in 'academic type1-aside'; do
  read -r edition variant <<<"$spec"
  stage="$edition-build"
  CIRCLE_PROBE_ENGINE=pdflatex bash "$kit/build.sh" "$repo" "$study" "$edition" ua-2 "$variant"
  from="$study/experiments/$edition-ua-2-$variant-pdftex"
  pdf="$study/results/circle3-$edition-tagging-probe.pdf"
  cp "$from/paper.pdf" "$pdf"
  cp "$from/build.log" "$study/results/$edition-tex.log"
  stage="$edition-validation"
  "$tools/verapdf/verapdf" --format json --flavour ua2 "$pdf" >"$study/results/$edition-verapdf.json"
  python3 - "$study/results/$edition-verapdf.json" <<'PY'
import json
import sys
with open(sys.argv[1]) as report:
    validation, = json.load(report)["report"]["jobs"][0]["validationResult"]
assert validation["compliant"], validation["statement"]
print(f'{validation["profileName"]}: {validation["details"]["failedRules"]} failed rules')
PY
  pdffonts "$pdf" >"$study/results/$edition-fonts.txt"
  stage="$edition-type1-and-structure"
  python3 -m venv "$study/verify-venv"
  "$study/verify-venv/bin/pip" install pikepdf==10.18.4
  "$study/verify-venv/bin/python" "$kit/check_tagged_type1.py" "$pdf" >"$study/results/$edition-structure.txt"
  cat "$study/results/$edition-structure.txt"
done
sha256sum "$study/results/"*.pdf
