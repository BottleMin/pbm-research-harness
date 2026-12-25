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
PLUGIN = "pbm-research"
SELECTOR = PLUGIN + "@" + MARKET
INDEX = Path(".agents/plugins/marketplace.json")
PACKAGE = Path("plugins") / PLUGIN
SOURCE = CODEX / "pbm-research-source"
CACHE = CODEX / "plugins/cache" / MARKET / PLUGIN
SKILLS = ("codex-settings-update", "goal-md", "meeting-presentation",
          "paper-visualization", "project-management", "writing-style")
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
        # Retire the former standalone writing skill without installing it again.
        for name in (*SKILLS, "paper-writing"):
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


def main(check):
    bundle = REPO / PACKAGE
    check_links(REPO / "plugins")
    check_links(REPO / ".agents")
    if {p.name for p in (bundle / "skills").iterdir() if p.is_dir()} != set(SKILLS):
        raise ValueError("unexpected plugin skill set")
    for name in SKILLS:
        if not (bundle / "skills" / name / "SKILL.md").is_file():
            raise ValueError(f"missing skill {name}")
    version = json.loads((bundle / ".codex-plugin/plugin.json").read_text())["version"]
    expected = files(bundle)
    old = list(standalone())
    check_links(SOURCE)
    if any(p.is_symlink() for p in (CODEX / "plugins", CACHE.parent.parent, CACHE.parent)):
        raise ValueError(f"symlink in plugin cache path {CACHE}")
    check_links(CACHE)
    if SOURCE.exists() and (not (SOURCE / INDEX).is_file() or (SOURCE / ".git").exists()):
        raise ValueError(f"unmanaged directory {SOURCE}")
    if check and not CODEX.is_dir():
        raise ValueError("plugin not installed")
    if not check:
        CODEX.mkdir(parents=True, exist_ok=True)
    markets = cli("marketplace", "list")["marketplaces"]
    registered = next((m for m in markets if m["name"] == MARKET), None)
    if registered and Path(registered["root"]).resolve() != SOURCE.resolve():
        raise ValueError(f"marketplace already registered elsewhere: {registered['root']}")
    for market in markets:
        if market["name"] != MARKET:
            for entry in cli("list", "--marketplace", market["name"])["installed"]:
                if entry["name"] == PLUGIN:
                    raise ValueError(f"another installation exists: {entry['pluginId']}")
    current = installed()
    synced = (registered and current and current["enabled"] and current["version"] == version
              and (SOURCE / INDEX).is_file()
              and (SOURCE / INDEX).read_bytes() == (REPO / INDEX).read_bytes()
              and files(SOURCE / PACKAGE) == expected and files(CACHE / version) == expected)
    if check and (not synced or old):
        raise ValueError(f"update required, standalone copies: {len(old)}")

    if not synced:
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
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify without installing")
    try:
        main(parser.parse_args().check)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"ERROR {error}")
