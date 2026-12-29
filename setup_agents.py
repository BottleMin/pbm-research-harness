"""Set up the Codex plugin and global instructions.

    bash setup.sh           install or update
    bash setup.sh --check   verify without changes

Local installs work offline. Updating a Git-backed Codex plugin requires network access.
"""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import install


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
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     allow_abbrev=False)
    parser.add_argument("--check", action="store_true", help="verify without changes")
    parser.add_argument("--agent", choices=("codex",), help=argparse.SUPPRESS)
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--plugin-only", action="store_true", help="leave global instructions alone")
    scope.add_argument("--instructions-only", action="store_true", help="leave plugins alone")
    args = parser.parse_args()
    if not shutil.which("codex"):
        sys.exit("ERROR codex is not installed")
    try:
        setup_codex(args)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"ERROR codex: {error}")
