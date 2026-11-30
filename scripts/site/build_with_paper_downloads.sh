#!/usr/bin/env bash
set -euo pipefail

# The current author-only release remains valid until the first dual-edition release.
# Use only published asset metadata, and never turn an API failure into a missing asset.
plop_available="$(gh api "repos/$GITHUB_REPOSITORY/releases/latest" --jq '
  .tag_name as $tag
  | [.assets[] | select(.state == "uploaded" and .size > 0) | .name] as $assets
  | (["circle3-paper-plop.pdf", "circle3-paper-plop-" + $tag + ".pdf"] - $assets | length == 0)
')"
case "$plop_available" in
  true|false) ;;
  *) echo 'Could not determine whether the PLoP edition is available.' >&2; exit 1 ;;
esac
config_dir="$(mktemp -d)"
trap 'rm -rf "$config_dir"' EXIT
config="$config_dir/paper-downloads.yml"
printf 'paper_plop_available: %s\n' "$plop_available" > "$config"
bundle exec jekyll build --trace --config "_config.yml,$config"
