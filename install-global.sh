#!/usr/bin/env bash
set -euo pipefail

if (( $# > 1 )) || [[ $# == 1 && $1 != --check ]]; then
  echo 'Usage: bash install-global.sh [--check]' >&2
  exit 2
fi
repo=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
src="$repo/root/.codex/AGENTS.md"
dir="${HOME:?}/.codex"
dest="$dir/AGENTS.md"

if [[ ! -s "$src" || -L "$dest" || ( -e "$dest" && ! -f "$dest" ) ]]; then
  echo "ERROR check source $src and destination $dest" >&2
  exit 1
fi
if cmp -s "$src" "$dest"; then
  echo "OK $dest"
  exit 0
fi
if [[ ${1:-} == --check ]]; then
  echo "MISMATCH $dest" >&2
  exit 1
fi

mkdir -p "$dir"
tmp=$(mktemp "$dir/.AGENTS.md.XXXXXX")
trap 'rm -f "$tmp"' EXIT
cp "$src" "$tmp"
cmp "$src" "$tmp"
if [[ -f "$dest" ]]; then
  backup=$(mktemp "$dir/AGENTS.md.bak.XXXXXX")
  cp "$dest" "$backup"
  cmp "$dest" "$backup"
  echo "BACKUP $backup"
fi
mv "$tmp" "$dest"
cmp "$src" "$dest"
echo "INSTALLED $dest"
