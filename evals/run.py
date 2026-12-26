"""Give the same skill, instructions and request to any agent and save comparable answers.

    python evals/run.py --agent claude --out ../eval-claude
    python evals/run.py --agent codex --out ../eval-codex -- --model MODEL
    python evals/run.py --agent claude --bare --out ../eval-installed

By default run.py delivers the skill. --bare sends only the request, which tests whether the
agent picks its installed skill, or gives a baseline when none is installed. Runs use the
account's quota. goal.md is checked automatically. Judge ideas by reading.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run as runner

CASES = Path(__file__).resolve().parent / "cases"
SKILL = {"goal": "goal-md", "partner": "research-ideation"}


def check_goal(text):
    """Return rule violations that need no judgement."""
    lines = [line for line in text.splitlines() if line.strip()]
    issues = [f"missing section {name}" for name in ("Concept", "Goal", "I/O", "Analysis")
              if not re.search(rf"^#+ .*{re.escape(name)}", text, re.M)]
    if len(lines) > 40:
        issues.append(f"{len(lines)} non-empty lines, limit 40")
    return issues


def evaluate(command, bare, case, number, out, timeout):
    dest = out / f"{case.name}-{number}"
    kind = case.name.split("-")[0]
    shutil.copytree(case, dest / "work", ignore=shutil.ignore_patterns("prompt.md"))
    with open(dest / "stderr.txt", "w", encoding="utf-8") as log:
        try:
            result = runner.run(command, (case / "prompt.md").read_text(encoding="utf-8"), dest / "work",
                                None if bare else runner.SKILLS / SKILL[kind], log, timeout)
        except subprocess.TimeoutExpired:
            return dest.name, [f"did not finish in {timeout / 60:g} minutes, see {dest / 'stderr.txt'}"]
    (dest / "answer.md").write_text(result.stdout, encoding="utf-8")
    if result.returncode:
        return dest.name, [f"exited {result.returncode}, see {dest / 'stderr.txt'}"]
    issues = [] if result.stdout.strip() else ["no answer"]
    if kind == "goal":
        goal = dest / "work/goal.md"
        issues += check_goal(goal.read_text(encoding="utf-8")) if goal.is_file() else ["goal.md not written"]
        if "?" not in result.stdout and "정해 주세요" not in result.stdout:
            issues.append("no question for the user in the answer")
    return dest.name, issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=lambda p: Path(p).resolve(), required=True, help="new folder for answers")
    parser.add_argument("--bare", action="store_true", help="send only the request")
    parser.add_argument("--case", choices=sorted(p.name for p in CASES.iterdir()), action="append")
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=2)
    runner.add_agent(parser)
    args, command = runner.parse(parser)
    if args.out.exists():
        parser.error(f"{args.out} already exists, give a new folder")
    args.out.mkdir(parents=True)
    cases = [p for p in sorted(CASES.iterdir()) if not args.case or p.name in args.case]
    jobs = [(command, args.bare, c, n, args.out, args.timeout * 60) for c in cases for n in range(1, args.runs + 1)]
    failed = False
    with ThreadPoolExecutor(args.jobs) as pool:
        for name, issues in pool.map(lambda job: evaluate(*job), jobs):
            print(f"{'FAIL' if issues else 'DONE'} {name}" + "".join(f"\n  {i}" for i in issues), flush=True)
            failed |= bool(issues)
    raise SystemExit(int(failed))
