"""Set up the shared instructions and plugin for each agent CLI found here.

    bash setup.sh           install or update
    bash setup.sh --check   verify without changes

Local installs work offline. Updating a Git-backed Codex plugin requires network access.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import install

CLAUDE = Path(os.environ.get("CLAUDE_CONFIG_DIR") or install.HOME / ".claude").absolute()
SHARED = CLAUDE / "AGENTS.md"
OLD_SHARED = CLAUDE / "pbm-research.md"
SOURCE = CLAUDE / "pbm-research-source"
INDEX = Path(".claude-plugin/marketplace.json")
MARKET = install.PLUGIN
SELECTOR = f"{install.PLUGIN}@{MARKET}"
IMPORT = f"@{SHARED.name}"
OLD_IMPORTS = (f"@{OLD_SHARED.name}", "@~/.codex/AGENTS.md")


def backup(path):
    saved = Path(tempfile.mkdtemp(prefix="pbm-backup-", dir=path.parent)) / path.name
    saved.write_bytes(path.read_bytes())
    print(f"BACKUP {saved}")


def write(path, data):
    """Replace a file after backing it up. Writing in place also works on a bind-mounted file."""
    if path.is_symlink():
        raise ValueError(f"refusing to change symlink {path}")
    old = path.read_bytes() if path.exists() else None
    if old == data:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    if old is not None:
        backup(path)
    try:
        path.write_bytes(data)
        if path.read_bytes() != data:
            raise ValueError(f"verification failed: {path}")
    except (OSError, ValueError):
        if old is None:
            path.unlink(missing_ok=True)
        else:
            path.write_bytes(old)
        raise
    print(f"UPDATED {path}")


def with_import(text):
    """Return CLAUDE.md with one import of the shared instructions and everything else unchanged."""
    lines = text.splitlines(keepends=True)
    found = [i for i, line in enumerate(lines) if line.strip() in (IMPORT, *OLD_IMPORTS)]
    if args.agent:
        found = [(name, setup) for name, setup in found if name == args.agent]
    if not found:
        return text + ("\n" if text and not text.endswith("\n") else "") + IMPORT + "\n"
    return "".join(IMPORT + "\n" if i == found[0] else line
                   for i, line in enumerate(lines) if i == found[0] or i not in found)


def claude(*args):
    result = subprocess.run(["claude", "plugin", *args], cwd=install.HOME, capture_output=True, text=True)
    if result.returncode:
        raise ValueError(f"claude plugin {' '.join(args)}: {(result.stderr or result.stdout).strip()}")
    return json.loads(result.stdout) if "--json" in args else None


def claude_plugin(check):
    bundle = install.REPO / install.PACKAGE
    version = json.loads((bundle / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]
    expected = {INDEX: (install.REPO / INDEX).read_bytes(),
                **{install.PACKAGE / name: data for name, data in install.files(bundle).items()}}
    plugins = [p for p in claude("list", "--json") if p["id"].split("@")[0] == install.PLUGIN]
    market = next((m for m in claude("marketplace", "list", "--json") if m["name"] == MARKET), None)
    ours = market and Path(market.get("path") or "/").resolve() == SOURCE.resolve()
    elsewhere = [p for p in plugins if p["id"] != SELECTOR or not ours]
    if elsewhere or (market and not ours):
        # An account or GitHub install already provides the skills. A second copy would compete with it.
        found = ", ".join(f"{p['id']} {p['version']}" for p in elsewhere) or f"marketplace {MARKET}"
        enabled = [p for p in plugins if p["enabled"]]
        status = ("MISSING" if not plugins else "DISABLED" if not enabled
                  else "OUTDATED" if any(p["version"] != version for p in enabled) else "SKIP")
        if check and status != "SKIP":
            raise ValueError(f"{status} plugin managed elsewhere: {found}, expected {version}")
        print(f"{status} Claude plugin, managed elsewhere: {found}, repository has {version}")
        return
    install.check_links(SOURCE)
    if SOURCE.exists() and not (SOURCE / INDEX).is_file():
        raise ValueError(f"unmanaged directory {SOURCE}")
    ready = plugins and plugins[0]["enabled"] and install.files(SOURCE) == expected
    if check and not ready:
        raise ValueError(f"plugin missing, disabled or different from {version}")
    if not ready:
        install_claude_plugin(bundle, market, plugins)
        entry = next((p for p in claude("list", "--json") if p["id"] == SELECTOR), None)
        if not entry or not entry["enabled"] or install.files(SOURCE) != expected:
            raise ValueError("plugin verification failed")
    print(f"OK Claude plugin: {SELECTOR} {version}")


def install_claude_plugin(bundle, market, plugins):
    # Claude loads this copy in place, so the repository can be removed afterwards.
    CLAUDE.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=CLAUDE) as tmp:
        stage, previous = Path(tmp) / "source", Path(tmp) / "previous"
        (stage / INDEX).parent.mkdir(parents=True)
        shutil.copy2(install.REPO / INDEX, stage / INDEX)
        shutil.copytree(bundle, stage / install.PACKAGE, ignore=install.IGNORE)
        if SOURCE.exists():
            SOURCE.rename(previous)
        try:
            stage.rename(SOURCE)
            if not market:
                claude("marketplace", "add", str(SOURCE))
            if not plugins:
                claude("install", SELECTOR, "--scope", "user")
            elif not plugins[0]["enabled"]:
                claude("enable", SELECTOR)
        except BaseException:
            if previous.exists():
                SOURCE.rename(Path(tmp) / "failed")
                previous.rename(SOURCE)
            raise


def claude_instructions(check):
    shared = (install.REPO / "AGENTS.md").read_bytes()
    memory = CLAUDE / "CLAUDE.md"
    text = memory.read_text(encoding="utf-8") if memory.exists() else ""
    if not check:
        write(SHARED, shared)
        write(memory, with_import(text).encode("utf-8"))
        if OLD_SHARED.is_file():  # Installed by 1.10 and earlier. Nothing imports it now.
            backup(OLD_SHARED)
            OLD_SHARED.unlink()
            print(f"REMOVED {OLD_SHARED}")
    elif not SHARED.is_file() or SHARED.read_bytes() != shared or with_import(text) != text:
        raise ValueError(f"{memory} does not import the current AGENTS.md")
    print(f"OK Claude instructions: {memory}")


def setup_claude(args):
    if not args.plugin_only:
        claude_instructions(args.check)
    if not args.instructions_only:
        claude_plugin(args.check)


def setup_codex(args):
    if not args.plugin_only:
        target = install.check_instruction_target()
        shared = (install.REPO / "AGENTS.md").read_bytes()
    if not args.instructions_only:
        install.main(args.check, upgrade_git=True)
    if not args.plugin_only:
        if not args.check:
            write(target, shared)
        install.check_instructions()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="verify without changes")
    parser.add_argument("--agent", choices=("codex", "claude"), help="only process this CLI")
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--plugin-only", action="store_true", help="leave global instructions alone")
    scope.add_argument("--instructions-only", action="store_true", help="leave plugins alone")
    args = parser.parse_args()
    agents = {"codex": setup_codex, "claude": setup_claude}
    found = [name for name in agents if (not args.agent or args.agent == name) and shutil.which(name)]
    if not found:
        sys.exit(f"ERROR {args.agent} is not installed" if args.agent else "ERROR neither codex nor claude is installed")
    failed = False
    for name in found:
        try:
            agents[name](args)
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            print(f"ERROR {name}: {error}", file=sys.stderr)
            failed = True
    sys.exit(failed)
