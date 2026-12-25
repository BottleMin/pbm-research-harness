#!/usr/bin/env bash
set -euo pipefail

case "${1:-}" in
  ""|--check|--project-only) ;;
  *) echo "Usage: bash install.sh [--check|--project-only]" >&2; exit 2 ;;
esac
if (( $# > 1 )); then echo "Usage: bash install.sh [--check|--project-only]" >&2; exit 2; fi

repo=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
target="${HOME:?}/.agents/skills"
skills=(paper-writing paper-visualization writing-style goal-md project-management meeting-presentation codex-settings-update)

if [[ ${1:-} == --project-only ]]; then skills=(project-management); fi

codex="${CODEX_HOME:-$HOME/.codex}/skills"
destination() {
  local primary="$target/$1" alternate="$codex/$1"
  if [[ -e "$alternate" || -L "$alternate" ]]; then
    if [[ -e "$primary" || -L "$primary" ]]; then
      echo "ERROR duplicate skill $1" >&2
      return 1
    fi
    echo "$alternate"
  else
    echo "$primary"
  fi
}

matches() {
  [[ -d "$dest" && ! -L "$dest" ]] &&
    diff -qr -x '__pycache__' -x '*.pyc' -x '*.pyo' "$src" "$dest" >/dev/null
}

# Validate every source and destination before changing any installation.
for skill in "${skills[@]}"; do
  src="$repo/skills/$skill"
  dest=$(destination "$skill")
  links=$(find "$src" -type l -print)
  if [[ ! -f "$src/SKILL.md" || -L "$repo/skills" || -n "$links" ]]; then
    echo "ERROR invalid source $src" >&2
    exit 1
  fi
done

status=0
for skill in "${skills[@]}"; do
  src="$repo/skills/$skill"
  dest=$(destination "$skill")
  # Check links before excluding caches, including broken links and the root.
  if [[ -e "$dest" || -L "$dest" ]]; then
    links=$(find -P "$dest" -type l -print)
    if [[ -n "$links" ]]; then
      echo "SKIPPED symlink in $dest" >&2
      status=1
      continue
    fi
  fi
  if matches; then
    echo "OK $skill"
    continue
  fi
  if [[ ${1:-} == --check ]]; then
    echo "MISMATCH $skill" >&2
    status=1
    continue
  fi

  root=$(dirname "$dest")
  mkdir -p "$root"
  stage=$(mktemp -d "$(dirname "$root")/copy-$skill.XXXXXX")
  cp -R "$src" "$stage/new"
  diff -qr "$src" "$stage/new"
  if [[ -e "$dest" ]]; then
    mv "$dest" "$stage/previous"
    echo "BACKUP $stage/previous"
  fi
  if ! mv "$stage/new" "$dest" || ! matches; then
    if [[ -e "$dest" ]]; then mv "$dest" "$stage/failed"; fi
    if [[ -e "$stage/previous" ]]; then mv "$stage/previous" "$dest"; fi
    echo "ERROR verification failed $dest" >&2
    exit 1
  fi
  if [[ ! -e "$stage/previous" ]]; then rmdir "$stage"; fi
  echo "INSTALLED $skill"
done
exit "$status"
