#!/usr/bin/env bash
# The versioned inputs below define the Linux paper toolchain used by CI and Release Publish.
set -euo pipefail
destination=$(realpath -m "$1")
requirements="$(cd "$(dirname "$0")" && pwd)/requirements-links.txt"
snapshot=https://texlive.info/tlnet-archive/2026/12/08/tlnet
mkdir -p "$destination"
exec 9>"$destination/install.lock"
flock 9
installed() {
  local tex="$destination/texlive/bin/x86_64-linux"
  local tool
  for tool in latex lualatex pdflatex bibtex latexmk tlmgr kpsewhich; do
    test -x "$tex/$tool" || return 1
  done
  "$tex/kpsewhich" --engine=luahbtex --format=fmt lualatex.fmt >/dev/null &&
    "$tex/kpsewhich" --engine=pdftex --format=fmt pdflatex.fmt >/dev/null &&
    "$tex/kpsewhich" -all tagpdf.sty >/dev/null &&
    "$destination/pandoc-3.1.11.1/bin/pandoc" --version >/dev/null &&
    "$destination/verapdf/verapdf" --version >/dev/null &&
    "$destination/python/bin/python" -c 'import pypdf; print("pypdf==" + pypdf.__version__)' |
      grep -Fxq "$(sed -n '1s/ .*//p' "$requirements")" &&
    test -r "$destination/fonts/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf" &&
    test -r "$destination/fonts/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf" &&
    test -r "$destination/fonts/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
}

for tool in pdfinfo pdffonts pdftotext pdftoppm java gpg; do
  if ! command -v "$tool" >/dev/null; then
    sudo apt-get update
    sudo apt-get install -y --no-install-recommends poppler-utils default-jre-headless gpg
    break
  fi
done
if [[ -f "$destination/.complete" ]] && installed; then
  printf '%s\n' "Reusing verified paper prerequisites at $destination"
  exit 0
fi
# Only clear components owned by this installer, under the fingerprinted directory.
rm -f "$destination/.complete"
rm -rf "$destination/"{texlive,pandoc-3.1.11.1,fonts,verapdf,python}

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"

download() {
  local url=$1 sha=$2 file=$3
  curl --fail --silent --show-error --location --retry 3 --output "$file" "$url"
  echo "$sha  $file" | sha256sum -c
}

download "$snapshot/install-tl-unx.tar.gz" 468e5aa6436c3a696e0d3f42ec9d76da1a5252dff4466c40be0e27224ec1508e texlive.tar.gz
download "$snapshot/tlpkg/texlive.tlpdb.xz" 2cf5d1e2bc52653067020824ba7e54ce3a0210453a64373e05bf51629aafdcb8 texlive.tlpdb.xz
tar -xzf texlive.tar.gz
cat >texlive.profile <<EOF
selected_scheme scheme-basic
TEXDIR $destination/texlive
TEXMFLOCAL $destination/texlive/texmf-local
TEXMFSYSCONFIG $destination/texlive/texmf-config
TEXMFSYSVAR $destination/texlive/texmf-var
TEXMFCONFIG $destination/texlive/user-config
TEXMFHOME $destination/texlive/user-tree
TEXMFVAR $destination/texlive/user-var
instopt_adjustpath 0
tlpdbopt_install_docfiles 0
tlpdbopt_install_srcfiles 0
EOF
# Feed the verified index to both TeX Live commands, including the plain-index fallback.
# TeX Live still verifies the signature on the uncompressed index and checks package containers.
xz -dc texlive.tlpdb.xz >texlive.tlpdb
cat >texlive-download <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
shift # TeX Live prepends the configured -- argument.
case "$2" in
  "$CIRCLE_TEX_REPOSITORY/tlpkg/texlive.tlpdb.xz") cp "$CIRCLE_TEX_INDEX.xz" "$1" ;;
  "$CIRCLE_TEX_REPOSITORY/tlpkg/texlive.tlpdb") cp "$CIRCLE_TEX_INDEX" "$1" ;;
  *) curl --fail --silent --show-error --location --retry 3 --output "$1" "$2" ;;
esac
EOF
chmod +x texlive-download
unset TEXLIVE_DOWNLOADER
export TEXLIVE_DOWNLOAD_PROGRAM="$work/texlive-download" TEXLIVE_DOWNLOAD_ARGS=--
export CIRCLE_TEX_INDEX="$work/texlive.tlpdb" CIRCLE_TEX_REPOSITORY="$snapshot"
installer=$(find . -maxdepth 2 -type f -name install-tl -print -quit)
perl "$installer" -verify-downloads -profile texlive.profile -repository "$snapshot"
export PATH="$destination/texlive/bin/x86_64-linux:$PATH"
tlmgr --verify-repo=all --repository "$snapshot" install \
  collection-latexrecommended collection-luatex \
  latexmk latex-lab tagpdf pdfmanagement pgf needspace parskip bookmark ec \
  libertine inconsolata newtx cmap xkeyval xstring totpages booktabs caption \
  comment environ etoolbox fancyhdr figureversions float footmisc fontaxes hyperxmp \
  microtype ncctools lualibs luatexbase natbib setspace textcase titlesec upquote \
  xcolor geometry enumitem fontspec framed zref preprint pbalance

download https://github.com/jgm/pandoc/releases/download/3.1.11.1/pandoc-3.1.11.1-linux-amd64.tar.gz 07635f6953201ee261bf90e821b8fe36c045e5a6fbae2ae6b1c2127715432942 pandoc.tar.gz
tar -xzf pandoc.tar.gz -C "$destination"
download https://deb.debian.org/debian/pool/main/f/fonts-noto/fonts-noto-core_20201225-2_all.deb 97978d09b68445fcf85342b106cd2e812d7813e3d5626f9884a5f344c3a55973 noto.deb
download https://deb.debian.org/debian/pool/main/f/fonts-dejavu/fonts-dejavu-core_2.37-8_all.deb 86635b3d25b3655fc11cb3ecc3af59f0bf19643b02b94f2de48bd10253cdba12 dejavu.deb
dpkg-deb -x noto.deb "$destination/fonts"
dpkg-deb -x dejavu.deb "$destination/fonts"

download https://software.verapdf.org/releases/1.30/verapdf-greenfield-1.30.4-installer.zip 04415ef3f149526a3048b9889723e81320ddf013bd891bcc7f0f297f3eadcc23 verapdf.zip
unzip -q verapdf.zip
(
  cd verapdf-greenfield-1.30.4
  printf '1\n%s\nO\n1\nN\nY\nN\nN\n1\n1\n1\n' "$destination/verapdf" | sh ./verapdf-install -console
)

python3 -m venv "$destination/python"
"$destination/python/bin/python" -m pip install --require-hashes --only-binary=:all: -r "$requirements"
installed
touch "$destination/.complete"
