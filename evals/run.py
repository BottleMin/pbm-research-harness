"""Run the same skill cases through Claude Code or Codex and save comparable answers.

    python evals/run.py claude --plugin plugins/pbm-research --out /tmp/claude-new
    python evals/run.py codex --out /tmp/codex-new

Claude loads --plugin for each run. Codex uses the plugin already installed by install.sh.
Each run starts in an empty folder holding only the case files. The CLI must be signed in,
and runs use the account's quota. goal.md is checked automatically. Judge ideas by reading.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

CASES = Path(__file__).resolve().parent / "cases"


def command(harness, plugin, prompt):
    if harness == "claude":
        cmd = ["claude", "-p", "--output-format", "stream-json", "--verbose",
               "--permission-mode", "acceptEdits"]
        return cmd + (["--plugin-dir", str(plugin)] if plugin else []) + ["--", prompt]
    return ["codex", "exec", "--json", "--skip-git-repo-check", "--sandbox", "workspace-write", prompt]


def check_goal(text):
    """Return rule violations that need no judgement."""
    lines = [line for line in text.splitlines() if line.strip()]
    issues = [f"missing section {name}" for name in ("Goal", "I/O", "Validation")
              if not re.search(rf"^#+ .*{re.escape(name)}", text, re.M)]
    if len(lines) > 40:
        issues.append(f"{len(lines)} non-empty lines, limit 40")
    return issues


def run(harness, plugin, case, number, out):
    dest = out / f"{case.name}-{number}"
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "work"
        shutil.copytree(case, work, ignore=shutil.ignore_patterns("prompt.md"))
        result = subprocess.run(command(harness, plugin, (case / "prompt.md").read_text(encoding="utf-8")),
                                cwd=work, capture_output=True, text=True, timeout=1200,
                                stdin=subprocess.DEVNULL)
        shutil.copytree(work, dest)
    (dest / "transcript.jsonl").write_text(result.stdout, encoding="utf-8")
    if result.returncode:
        return dest.name, [f"{harness} exited {result.returncode}: {(result.stderr or result.stdout)[-500:]}"]
    if not case.name.startswith("goal-"):
        return dest.name, []
    goal = dest / "goal.md"
    return dest.name, check_goal(goal.read_text(encoding="utf-8")) if goal.is_file() else ["goal.md not written"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("harness", choices=("claude", "codex"))
    parser.add_argument("--plugin", type=lambda p: Path(p).resolve(strict=True))
    parser.add_argument("--out", type=Path, required=True, help="new folder for answers")
    parser.add_argument("--case", choices=sorted(p.name for p in CASES.iterdir()), action="append")
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=2)
    args = parser.parse_args()
    if args.plugin and args.harness == "codex":
        parser.error("codex uses the installed plugin. Run install.sh first")
    args.out.mkdir(parents=True)
    cases = [p for p in sorted(CASES.iterdir()) if not args.case or p.name in args.case]
    jobs = [(args.harness, args.plugin, c, n, args.out) for c in cases for n in range(1, args.runs + 1)]
    failed = False
    with ThreadPoolExecutor(args.jobs) as pool:
        for name, issues in pool.map(lambda job: run(*job), jobs):
            print(f"{'FAIL' if issues else 'DONE'} {name}" + "".join(f"\n  {i}" for i in issues), flush=True)
            failed |= bool(issues)
    raise SystemExit(int(failed))
