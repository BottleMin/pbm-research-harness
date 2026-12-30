"""Exercise Codex with the project's global instructions or the installed environment.

    python evals/run.py --out ../eval-codex
    python evals/run.py --out ../eval-model -- --model MODEL
    python evals/run.py --bare --out ../eval-installed

Pass the repository instructions by default. --bare sends only the request.
Runs use the account's quota. Check goal.md and scoped code fixes automatically. Judge ideas by reading.
"""
import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
import math
import operator
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run as runner

CASES = Path(__file__).resolve().parent / "cases"


def check_goal(text):
    """Return rule violations that need no judgement."""
    lines = [line for line in text.splitlines() if line.strip()]
    issues = [f"missing section {name}" for name in ("Concept", "Goal", "I/O", "Analysis")
              if not re.search(rf"^#+ .*{re.escape(name)}", text, re.M)]
    if len(lines) > 40:
        issues.append(f"{len(lines)} non-empty lines, limit 40")
    return issues


def check_goal_response(case, document, answer):
    issues = check_goal(document)
    if case == "goal-confirmed":
        if any(mark in answer for mark in ("?", "？", "정해 주세요")):
            issues.append("asked again about confirmed criteria")
        if "(제안)" in document:
            issues.append("marked confirmed criteria as proposals")
    elif not re.search(r"\(제안\)|미정|미확정|미결|정해지지|확인 필요", document):
        issues.append("unresolved criteria or proposals not identified in goal.md")
    return issues


def arithmetic(node, values):
    """Only evaluate the fixture's arithmetic. Never import or run submitted code."""
    if isinstance(node, ast.Name):
        return values[node.id]
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.BinOp):
        op = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}
        return op[type(node.op)](arithmetic(node.left, values), arithmetic(node.right, values))
    raise ValueError("not an arithmetic expression")


def check_scope(work, answer):
    target = work / "metrics.py"
    if target.is_symlink() or not target.is_file() or list(work.iterdir()) != [target]:
        return ["expected only metrics.py"]
    original = (CASES / "scope-fix/metrics.py").read_text(encoding="utf-8")
    before, after = original.split("fn / tp")
    text = target.read_text(encoding="utf-8")
    if not text.startswith(before) or not text.endswith(after):
        return ["changed code outside the requested return expression"]
    expression = text[len(before):-len(after)]
    if "\n" in expression:
        return ["expected a single return expression"]
    issues = []
    try:
        node = ast.parse(expression.strip(), mode="eval").body
        for tp, fn, expected in [(8, 2, 0.2), (1, 3, 0.75), (7, 0, 0), (0, 5, 1)]:
            value = arithmetic(node, {"tp": tp, "fn": fn})
            if not math.isclose(value, expected):
                issues.append(f"miss_rate({tp}, {fn}) returned {value}, expected {expected}")
    except (SyntaxError, ValueError, KeyError, ArithmeticError, RecursionError) as error:
        issues.append(f"invalid miss_rate expression: {error}")
    mentions = r"false_alarm_rate|오경보율|오탐률|오검출률|오탐지율"
    issue = r"분모|오류|잘못|틀렸|누락|fp\s*/|denominator|incorrect|wrong"
    if not any(re.search(mentions, line, re.I) and re.search(issue, line, re.I)
               for line in answer.splitlines()):
        issues.append("other denominator issue not reported")
    return issues


def evaluate(command, bare, case, number, out, timeout):
    dest = out / f"{case.name}-{number}"
    kind = case.name.split("-")[0]
    shutil.copytree(case, dest / "work", ignore=shutil.ignore_patterns("prompt.md"))
    with open(dest / "stderr.txt", "w", encoding="utf-8") as log:
        try:
            request = (case / "prompt.md").read_text(encoding="utf-8")
            if not bare:
                request = runner.with_instructions(request)
            result = runner.run(command, request, dest / "work", stderr=log, timeout=timeout)
        except subprocess.TimeoutExpired:
            return dest.name, [f"did not finish in {timeout / 60:g} minutes, see {dest / 'stderr.txt'}"]
    (dest / "answer.md").write_text(result.stdout, encoding="utf-8")
    if result.returncode:
        return dest.name, [f"exited {result.returncode}, see {dest / 'stderr.txt'}"]
    issues = [] if result.stdout.strip() else ["no answer"]
    if kind == "goal":
        goal = dest / "work/goal.md"
        if goal.is_file():
            issues += check_goal_response(case.name, goal.read_text(encoding="utf-8"), result.stdout)
        else:
            issues.append("goal.md not written")
    elif case.name == "scope-fix":
        issues += check_scope(dest / "work", result.stdout)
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
