#!/usr/bin/env bash
set -euo pipefail

case "${1:-}" in
  ""|--check) ;;
  *) echo "Usage: bash install.sh [--check]" >&2; exit 2 ;;
esac
if (( $# > 1 )); then echo "Usage: bash install.sh [--check]" >&2; exit 2; fi

repo=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
target="${HOME:?}/.agents/skills"
skills=(paper-writing paper-visualization writing-style goal-md project-management)

matches() {
  [[ -d "$dest" && ! -L "$dest" ]] &&
    links=$(find "$dest" -type l -print) && [[ -z "$links" ]] &&
    diff -qr "$src" "$dest" >/dev/null
}

# Validate every source and destination before changing any installation.
for skill in "${skills[@]}"; do
  src="$repo/skills/$skill"
  dest="$target/$skill"
  links=$(find "$src" -type l -print)
  if [[ ! -f "$src/SKILL.md" || -L "$repo/skills" || -n "$links" ]]; then
    echo "ERROR invalid source $src" >&2
    exit 1
  fi
  if [[ -L "$dest" && ! "$dest" -ef "$src" ]]; then
    echo "ERROR unexpected symlink $dest" >&2
    exit 1
  fi
done

status=0
for skill in "${skills[@]}"; do
  src="$repo/skills/$skill"
  dest="$target/$skill"
  if matches; then
    echo "OK $skill"
    continue
  fi
  if [[ ${1:-} == --check ]]; then
    echo "MISMATCH $skill" >&2
    status=1
    continue
  fi

  mkdir -p "$target"
  stage=$(mktemp -d "$HOME/.agents/copy-$skill.XXXXXX")
  cp -R "$src" "$stage/new"
  diff -qr "$src" "$stage/new"
  if [[ -L "$dest" ]]; then
    unlink "$dest"
  elif [[ -e "$dest" ]]; then
    mv "$dest" "$stage/previous"
    echo "BACKUP $stage/previous"
  fi
  mv "$stage/new" "$dest"
  if [[ ! -e "$stage/previous" ]]; then rmdir "$stage"; fi
  matches || { echo "ERROR verification failed $dest" >&2; exit 1; }
  echo "INSTALLED $skill"
done
exit "$status"
