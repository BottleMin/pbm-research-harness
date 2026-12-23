#!/usr/bin/env bash
set -euo pipefail

case "${1:-}" in
  ""|--check|--project-only) ;;
  *) echo "Usage: bash install.sh [--check|--project-only]" >&2; exit 2 ;;
esac
if (( $# > 1 )); then echo "Usage: bash install.sh [--check|--project-only]" >&2; exit 2; fi

repo=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
target="${HOME:?}/.agents/skills"
skills=(paper-writing paper-visualization writing-style goal-md project-management)

if [[ ${1:-} == --project-only ]]; then skills=(project-management); fi

codex="${CODEX_HOME:-$HOME/.codex}/skills"
project_root="$target"
# Keep an existing installation in place, including a renamed Codex-only install.
if [[ -e "$codex/project-management" || -L "$codex/project-management" ]] ||
   { [[ ! -e "$target/project-management" && ! -L "$target/project-management" ]] &&
     [[ -e "$codex/research-project" || -L "$codex/research-project" ]]; }; then
  project_root="$codex"
fi

destination() {
  if [[ "$1" == project-management ]]; then
    echo "$project_root/$1"
  else
    echo "$target/$1"
  fi
}

matches() {
  [[ -d "$dest" && ! -L "$dest" ]] &&
    links=$(find "$dest" -type l -print) && [[ -z "$links" ]] &&
    diff -qr "$src" "$dest" >/dev/null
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
  if [[ -L "$dest" && ! "$dest" -ef "$src" ]]; then
    echo "ERROR unexpected symlink $dest" >&2
    exit 1
  fi
done

status=0
for skill in "${skills[@]}"; do
  src="$repo/skills/$skill"
  dest=$(destination "$skill")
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
  if [[ -L "$dest" ]]; then
    mv "$dest" "$stage/previous"
  elif [[ -e "$dest" ]]; then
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

# Run even when project-management was already current. Move legacy links
# themselves, never their targets. Keep the backup outside skill discovery.
for root in "$target" "$codex"; do
  legacy="$root/research-project"
  if [[ ! -e "$legacy" && ! -L "$legacy" ]]; then continue; fi
  if [[ ${1:-} == --check ]]; then
    echo "MIGRATION PENDING $legacy" >&2
    status=1
    continue
  fi
  if [[ ! -L "$legacy" && ! -f "$legacy/SKILL.md" ]]; then
    echo "ERROR unrecognized legacy path $legacy" >&2
    exit 1
  fi
  backup=$(mktemp -d "$(dirname "$root")/legacy-skill.XXXXXX")
  mv "$legacy" "$backup/research-project"
  echo "MIGRATED $legacy -> $project_root/project-management"
  echo "BACKUP $backup/research-project"
done
exit "$status"
