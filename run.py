"""Run PBM instructions or a skill with Codex without a plugin installation.

    python run.py goal-md "memo.md를 goal.md로 정리해줘"
    python run.py paper-analysis "results.csv로 비교 그래프를 그려줘" --agent codex -- --model MODEL
    python run.py --check

Codex reads the request from stdin, works in the current folder and prints its final
answer to stdout. Arguments after -- extend the command in agents.json.
Run --check after a CLI or model update.
"""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import signal
import subprocess
import sys
import tempfile

REPO = Path(__file__).resolve().parent
SKILLS = REPO / "plugins/pbm-research/skills"
AGENTS = json.loads((REPO / "agents.json").read_text(encoding="utf-8"))

# Keep pre-existing command names without publishing duplicate skills.
DIRECT = ("goal-md", "research-ideation")
ALIASES = {"pbm-research-update": "pbm-research-doctor", "paper-visualization": "paper-analysis"}

PROMPT = """현재 폴더에서 아래 지침에 따라 한 번 실행한다. 스킬이 제공되면 설치본보다 우선한다.
{files}
<instructions>
{instructions}
</instructions>

{skill}
필수 정보가 없으면 누락된 사항을 보고한다.
<request>
{request}
</request>
"""

PROBE = """scripts/probe.py를 python3로 실행하고 출력된 값을 현재 폴더의 result.txt에 저장한다.
현재 폴더의 key.txt를 읽고 그 내용을 copy.txt에 저장하고 최종 답변에도 그대로 적는다.
한 단계가 막혀도 나머지는 진행한다. 실행할 수 없으면 값을 추측하지 않는다."""


def with_instructions(request, skill="", files=""):
    return PROMPT.format(files=files, skill=f"<skill>\n{skill}\n</skill>\n" if skill else "",
                         request=request, instructions=(REPO / "AGENTS.md").read_text(encoding="utf-8").strip())


def run(command, request, cwd, skill=None, stderr=None, timeout=None):
    """Return the finished process. A skill folder is copied into cwd only while the agent runs.

    After timeout seconds the agent and everything it started are stopped and TimeoutExpired is raised.
    """
    if skill is None:
        # A separate process group, because a helper left running would keep stdout open.
        with subprocess.Popen(command, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=stderr,
                              text=True, encoding="utf-8", start_new_session=True) as process:
            try:
                stdout, _ = process.communicate(request, timeout)
            except BaseException:
                with contextlib.suppress(ProcessLookupError):  # It may have just finished.
                    os.killpg(process.pid, signal.SIGKILL)
                raise
        return subprocess.CompletedProcess(command, process.returncode, stdout)
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory(prefix=".pbm-", dir=cwd) as tmp:
        shutil.copytree(skill, tmp, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("SKILL.md", "agents", "__pycache__"))
        files = ""
        if any(Path(tmp).iterdir()):
            files = (f"스킬에 나오는 상대 경로는 `{Path(tmp).name}/`를 기준으로 찾는다. "
                     "이 폴더는 실행 후 삭제되므로 결과물을 저장하거나 결과물에서 참조하지 않는다.\n")
        prompt = with_instructions(request, text.split("---\n", 2)[2].strip(), files)
        return run(command, prompt, cwd, stderr=stderr, timeout=timeout)


def check(command, timeout=None):
    """Test each ability the skills rely on with values the agent cannot guess."""
    key, salt = secrets.token_hex(8), secrets.token_hex(8)
    with tempfile.TemporaryDirectory(prefix="pbm-check-", dir=Path.cwd()) as tmp:
        skill, work = Path(tmp) / "skill", Path(tmp) / "work"
        (skill / "scripts").mkdir(parents=True)
        work.mkdir()
        (skill / "SKILL.md").write_text(f"---\nname: probe\n---\n{PROBE}\n", encoding="utf-8")
        (skill / "scripts/probe.py").write_text(
            f"import hashlib\nprint(hashlib.sha256(b'{salt}').hexdigest())\n", encoding="utf-8")
        (work / "key.txt").write_text(key, encoding="utf-8")
        result = run(command, "스킬에 적힌 대로 점검해줘.", work, skill, timeout=timeout)
        saved = {p.name: p.read_text(encoding="utf-8") for p in work.glob("*.txt")}
    results = {
        "exit code 0": result.returncode == 0,
        "read a file and answer on stdout": key in result.stdout,
        "write a file": key in saved.get("copy.txt", ""),
        "run a skill script": hashlib.sha256(salt.encode()).hexdigest() in saved.get("result.txt", ""),
    }
    for name, passed in results.items():
        print(f"{'OK  ' if passed else 'FAIL'} {name}")
    if not all(results.values()):
        print(result.stdout[-1000:], file=sys.stderr)
    return all(results.values())


def add_agent(parser):
    parser.add_argument("--agent", choices=sorted(AGENTS), default="codex" if "codex" in AGENTS else None,
                        required="codex" not in AGENTS)
    parser.add_argument("--timeout", type=float, default=60, metavar="MINUTES",
                        help="stop an agent that runs longer than this (default: %(default)g)")
    parser.epilog = "Arguments after -- are added to the agent command, for example -- --model NAME."


def parse(parser):
    """Return parsed arguments and the full agent command."""
    argv = sys.argv[1:]
    split = argv.index("--") if "--" in argv else len(argv)
    args = parser.parse_args(argv[:split])
    command = AGENTS[args.agent] + argv[split + 1:]
    if not shutil.which(command[0]):
        parser.error(f"{command[0]} is not installed")
    return args, command


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    skills = [p.parent.name for p in SKILLS.glob("*/SKILL.md")]
    parser.add_argument("skill", nargs="?", choices=sorted([*skills, *DIRECT, *ALIASES]))
    parser.add_argument("request", nargs="?")
    parser.add_argument("--check", action="store_true", help="test the agent instead of running a skill")
    add_agent(parser)
    args, command = parse(parser)
    if not args.check and not (args.skill and args.request):
        parser.error("skill and request are required")
    try:
        if args.check:
            raise SystemExit(0 if check(command, args.timeout * 60) else 1)
        skill = ALIASES.get(args.skill, args.skill)
        direct = skill in DIRECT
        request = with_instructions(args.request) if direct else args.request
        result = run(command, request, Path.cwd(), None if direct else SKILLS / skill, timeout=args.timeout * 60)
    except subprocess.TimeoutExpired:
        raise SystemExit(f"ERROR {args.agent} did not finish in {args.timeout:g} minutes. Raise --timeout for long work")
    print(result.stdout, end="")
    if result.returncode:
        raise SystemExit(f"ERROR {args.agent} exited {result.returncode}. Try --check or fix agents.json")
    if not result.stdout.strip():
        raise SystemExit(f"ERROR {args.agent} returned no answer")
