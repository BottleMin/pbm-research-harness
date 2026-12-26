"""Register one persistent local marketplace and retire standalone copies safely."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

REPO = Path(__file__).resolve().parent
HOME = Path.home()
CODEX = Path(os.environ.get("CODEX_HOME") or HOME / ".codex").absolute()
MARKET = "pbm-research-codex"
GITHUB_REPO = "BottleMin/pbm-research-harness"
PLUGIN = "pbm-research"
SELECTOR = PLUGIN + "@" + MARKET
INDEX = Path(".agents/plugins/marketplace.json")
PACKAGE = Path("plugins") / PLUGIN
SOURCE = CODEX / "pbm-research-source"
CACHE = CODEX / "plugins/cache" / MARKET / PLUGIN
SKILLS = ("goal-md", "meeting-presentation", "pbm-research-clear", "pbm-research-doctor", "pbm-research-update",
          "paper-visualization", "research-ideation", "writing-style")
# Codex finds nested skills. Claude reads only direct children, so this stays out of its plugin.
CODEX_ONLY = ("pbm-research-clear",)
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo")


def cli(*args):
    result = subprocess.check_output(["codex", "plugin", *args, "--json"], cwd=HOME)
    return json.loads(result)


def check_links(path):
    # Inspect even ignored cache entries and broken links before copying or moving.
    if path.is_symlink() or any(p.is_symlink() for p in path.rglob("*")):
        raise ValueError(f"symlink in {path}")


def files(root):
    return {p.relative_to(root): p.read_bytes() for p in root.rglob("*")
            if p.is_file() and not IGNORE(root, p.relative_to(root).parts)}


def standalone():
    for root in (HOME / ".agents/skills", CODEX / "skills"):
        if root.is_symlink() or root.parent.is_symlink():
            raise ValueError(f"symlink in skill root {root}")
        # Back up retired standalone skills outside the discovery paths.
        for name in (*SKILLS, "research-partner", "codex-settings-update", "paper-writing", "project-management"):
            path = root / name
            if path.is_symlink() or path.exists():
                check_links(path)
                if not (path / "SKILL.md").is_file():
                    raise ValueError(f"unknown directory {path}")
                yield path


def installed():
    plugins = cli("list", "--marketplace", MARKET)["installed"]
    return next((p for p in plugins if p["pluginId"] == SELECTOR), None)


def backup(path, folder):
    dest = folder / path.name
    path.rename(dest)
    print(f"BACKUP {dest}")
    return dest


def check_instruction_target():
    path = CODEX / "AGENTS.md"
    override = CODEX / "AGENTS.override.md"
    if path.is_symlink() or override.is_symlink():
        raise ValueError("global instructions use a symlink, check manually")
    if override.exists() and override.read_bytes().strip():
        raise ValueError(f"global instructions overridden by {override}")
    return path


def check_instructions():
    path = check_instruction_target()
    if not path.is_file():
        raise ValueError(f"missing {path}")
    if path.read_bytes() != (REPO / "AGENTS.md").read_bytes():
        raise ValueError(f"{path} differs from repository AGENTS.md")
    print(f"OK global instructions: {path}")


def check_paths():
    check_links(SOURCE)
    if any(p.is_symlink() for p in (CODEX / "plugins", CACHE.parent.parent, CACHE.parent)):
        raise ValueError(f"symlink in plugin cache path {CACHE}")
    check_links(CACHE)
    if SOURCE.exists() and (not (SOURCE / INDEX).is_file() or (SOURCE / ".git").exists()):
        raise ValueError(f"unmanaged directory {SOURCE}")


def remaining_instructions(path):
    # Only a complete, unique block of whole lines belongs to PBM.
    original = path.read_bytes()
    lines = original.splitlines(keepends=True)
    block = (REPO / "AGENTS.md").read_bytes().splitlines()
    text = original.splitlines()
    matches = [i for i in range(len(text)) if text[i:i + len(block)] == block]
    if not block or len(matches) != 1:
        print(f"SKIP {path}: no unique PBM block, preserved for manual review")
        return None
    i = matches[0]
    return original, b"".join(lines[:i] + lines[i + len(block):])


def clear(include_instructions):
    if not CODEX.exists():
        print("No local Codex installation")
        return
    check_paths()
    markets = cli("marketplace", "list")["marketplaces"]
    registered = next((m for m in markets if m["name"] == MARKET), None)
    if registered and Path(registered["root"]).resolve() != SOURCE.resolve():
        raise ValueError("refusing to remove a marketplace registered elsewhere")
    if SOURCE.exists() and json.loads((SOURCE / INDEX).read_bytes()) != json.loads((REPO / INDEX).read_bytes()):
        raise ValueError("refusing to remove a modified or shared marketplace")
    current = installed()
    path = CODEX / "AGENTS.md"
    instructions = None
    if include_instructions:
        if path.is_symlink():
            raise ValueError(f"refusing to change symlink {path}")
        if path.is_file():
            if path.samefile(REPO / "AGENTS.md"):
                raise ValueError("global instructions point to the repository file")
            instructions = remaining_instructions(path)
    if not (registered or current or CACHE.exists() or SOURCE.exists() or instructions):
        print("No managed PBM installation to remove")
        return

    folder = Path(tempfile.mkdtemp(prefix="pbm-backup-", dir=CODEX))
    print(f"BACKUP {folder}", flush=True)
    if instructions:
        original, remaining = instructions
        (folder / path.name).write_bytes(original)
        if (folder / path.name).read_bytes() != original:
            raise ValueError("could not verify instructions backup")
    # Move both trees out of discovery before the CLI deletes its cache.
    moved = []
    try:
        for tree in (CACHE, SOURCE):
            if tree.exists():
                moved.append((tree, backup(tree, folder)))
        if current:
            cli("remove", SELECTOR)
        if registered:
            cli("marketplace", "remove", MARKET)
        if installed() or any(m["name"] == MARKET for m in cli("marketplace", "list")["marketplaces"]):
            raise ValueError("PBM registration still present")
    except BaseException:
        for tree, saved in reversed(moved):
            if not tree.exists():
                saved.rename(tree)
        raise
    if registered or current or moved:
        print(f"REMOVED {SELECTOR}")
    if instructions:
        if path.is_symlink() or path.read_bytes() != original:
            raise ValueError("global instructions changed during removal, left untouched")
        if remaining:
            replacement = folder / "remaining"
            replacement.write_bytes(remaining)
            replacement.chmod(0o600)
            replacement.replace(path)
        else:
            path.unlink()
        print(f"REMOVED PBM instructions from {path}")


def marketplace_root(registered, allow_git):
    """Only inspect Git snapshots. Never let the local installer replace one."""
    if not registered:
        return SOURCE
    root = Path(registered["root"])
    origin = registered.get("marketplaceSource", {})
    if origin.get("sourceType") == "git":
        if not allow_git:
            raise ValueError("Git marketplace is managed by Codex, use codex plugin marketplace upgrade " + MARKET)
        url = origin.get("source", "").lower().removesuffix("/").removesuffix(".git")
        repo = GITHUB_REPO.lower()
        if url not in (f"https://github.com/{repo}", f"ssh://git@github.com/{repo}", f"git@github.com:{repo}"):
            raise ValueError(f"unexpected Git marketplace source, expected {GITHUB_REPO}")
        if root.is_symlink():
            raise ValueError(f"symlink in {root}")
        check_links(root / ".agents")
        check_links(root / "plugins")
        return root
    if root.resolve() != SOURCE.resolve():
        raise ValueError(f"marketplace already registered elsewhere: {root}")
    return SOURCE


def main(check, *, upgrade_git=False):
    bundle = REPO / PACKAGE
    check_links(REPO / "plugins")
    check_links(REPO / ".agents")
    skills = {p.parent.relative_to(bundle / "skills").as_posix() for p in (bundle / "skills").rglob("SKILL.md")}
    if skills != {f"codex/{name}" if name in CODEX_ONLY else name for name in SKILLS}:
        raise ValueError("unexpected plugin skill set")
    version = json.loads((bundle / ".codex-plugin/plugin.json").read_text())["version"]
    expected = files(bundle)
    old = list(standalone())
    check_paths()
    if check and not CODEX.is_dir():
        raise ValueError("plugin not installed")
    if not check:
        CODEX.mkdir(parents=True, exist_ok=True)
    markets = cli("marketplace", "list")["marketplaces"]
    registered = next((m for m in markets if m["name"] == MARKET), None)
    root = marketplace_root(registered, check or upgrade_git)
    for market in markets:
        if market["name"] != MARKET:
            for entry in cli("list", "--marketplace", market["name"])["installed"]:
                if entry["name"] == PLUGIN:
                    raise ValueError(f"another installation exists: {entry['pluginId']}")
    current = installed()
    if (upgrade_git and not check and registered
            and registered.get("marketplaceSource", {}).get("sourceType") == "git"):
        if not current or not current["enabled"] or old:
            raise ValueError("Git update requires an enabled PBM plugin without standalone copies")
        result = cli("marketplace", "upgrade", MARKET)
        if result.get("errors"):
            raise ValueError(f"Git marketplace upgrade failed: {result['errors']}")
        # Re-read the registered snapshot and installed cache before changing the prompt.
        return main(check=True)
    mismatch = None
    if not registered or not current:
        mismatch = "marketplace or plugin not installed"
    elif not current["enabled"]:
        mismatch = "plugin disabled"
    elif current["version"] != version:
        mismatch = f"installed {current['version']}, expected {version}"
    elif not (root / INDEX).is_file() or (root / INDEX).read_bytes() != (REPO / INDEX).read_bytes():
        mismatch = "marketplace index differs"
    elif files(root / PACKAGE) != expected:
        mismatch = "marketplace source differs"
    elif files(CACHE / version) != expected:
        mismatch = "installed plugin files differ"

    if check:
        if old:
            copies = "standalone copies: " + ", ".join(map(str, old))
            mismatch = f"{mismatch}, {copies}" if mismatch else copies
        if mismatch:
            raise ValueError(mismatch)
        print(f"OK {SELECTOR} {version} ({len(SKILLS)} skills)")
        return

    if mismatch:
        install(registered, current, bundle, version, expected)
    # Only verified installations can replace legacy skills, including the updater.
    backups = {}
    for path in old:
        base = path.parent.parent
        if base not in backups:
            backups[base] = Path(tempfile.mkdtemp(prefix="pbm-backup-", dir=base))
        backup(path, backups[base])
    print(f"OK {SELECTOR} ({len(SKILLS)} skills)")


def install(registered, current, bundle, version, expected):
    # Keep the marketplace usable after a temporary clone is removed.
    with tempfile.TemporaryDirectory(dir=CODEX) as tmp:
        stage = Path(tmp) / "source"
        (stage / INDEX).parent.mkdir(parents=True)
        shutil.copy2(REPO / INDEX, stage / INDEX)
        shutil.copytree(bundle, stage / PACKAGE, ignore=IGNORE)
        previous = Path(tmp) / "previous"
        if SOURCE.exists():
            SOURCE.rename(previous)
        saved = None
        added_market = added_plugin = False
        try:
            stage.rename(SOURCE)
            if not registered:
                cli("marketplace", "add", str(SOURCE))
                added_market = True
            if CACHE.exists():
                saved = backup(CACHE, Path(tempfile.mkdtemp(prefix="pbm-backup-", dir=CODEX)))
            result = cli("add", SELECTOR)
            added_plugin = not current
            entry = installed()
            if (Path(result["installedPath"]).resolve() != (CACHE / version).resolve()
                    or files(CACHE / version) != expected or not entry or not entry["enabled"]):
                raise ValueError("plugin verification failed")
        except BaseException:
            if saved:
                if CACHE.exists():
                    CACHE.rename(Path(tmp) / "failed-cache")
                saved.rename(CACHE)
                saved.parent.rmdir()
            if added_plugin and not saved:
                cli("remove", SELECTOR)
            if added_market:
                cli("marketplace", "remove", MARKET)
            if SOURCE.exists():
                SOURCE.rename(Path(tmp) / "failed")
            if previous.exists():
                previous.rename(SOURCE)
            raise
    print(f"INSTALLED {SELECTOR} {version}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="verify the CLI plugin without installing")
    mode.add_argument("--doctor", action="store_true", help="verify local global instructions and CLI plugin")
    mode.add_argument("--clear", action="store_true", help="back up and remove PBM plugin and local PBM instructions")
    mode.add_argument("--clear-plugin", action="store_true", help="back up and remove only the CLI plugin")
    args = parser.parse_args()
    failed = False
    if args.doctor:
        try:
            check_instructions()
        except (OSError, ValueError) as error:
            print(f"ERROR global instructions: {error}", file=sys.stderr)
            failed = True
    try:
        if args.clear or args.clear_plugin:
            clear(args.clear)
        else:
            main(args.check or args.doctor)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"ERROR {SELECTOR}: {error}")
    if failed:
        sys.exit(1)
