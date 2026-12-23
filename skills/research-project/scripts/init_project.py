"""Create a research project or ensure Git for an existing directory."""
import argparse
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    parser.add_argument("--git", action="store_true", help=argparse.SUPPRESS)  # legacy
    parser.add_argument("--git-only", action="store_true",
                        help="Ensure Git in an existing directory without scaffolding")
    args = parser.parse_args()
    root = args.target.expanduser().absolute()
    if args.git_only:
        if not root.is_dir():
            parser.error("Git-only mode requires an existing directory.")
    elif root.exists() or root.is_symlink():
        parser.error("Target already exists. Use --git-only to check Git.")
    elif not root.parent.is_dir():
        parser.error("Parent directory must exist.")

    probe_dir = root if args.git_only else root.parent
    try:
        probe = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"], cwd=probe_dir,
            capture_output=True, text=True, env=git_env()
        )
    except FileNotFoundError:
        parser.error("Git is unavailable.")
    if probe.returncode:
        if not probe.stderr.startswith("fatal: not a git repository (or any"):
            parser.error(probe.stderr.strip())
        for directory in (probe_dir.resolve(), *probe_dir.resolve().parents):
            marker = directory / ".git"
            if marker.exists() or marker.is_symlink():
                parser.error(f"Cannot verify existing Git metadata at {marker}")

    if not args.git_only:
        root.mkdir()
    if probe.returncode:
        subprocess.run(["git", "init", "-q"], cwd=root, check=True, env=git_env())
        print(f"Initialized Git: {root}")
    else:
        print(f"Using existing Git: {probe.stdout.strip()}")
    if args.git_only:
        return
    for folder in ("src", "tests", "data", "configs", "docs", "reports"):
        (root / folder).mkdir()
    files = {
        "README.md": f"""# {root.name}

[프로젝트 구조와 설계 기록](docs/README.md)

## 연구 질문
검증할 가설과 기준 지표를 적으세요.

## 재현 방법
환경 설치, 데이터 준비, 기준 실행 및 평가 명령을 구현한 후 기록하세요.
configs/baseline.json은 예시 설정입니다. 아직 실행 코드는 없습니다.
src/에 코드를, tests/에 작은 검증 사례를 추가하세요.

## 실험 관리
실행마다 runs/<run_id>/에 최종 설정, Git SHA와 변경 여부, 데이터 버전,
환경, 명령, 지표를 기록하세요. runs/는 별도로 백업하세요.
주요 결과는 reports/experiments.md에 연결하세요.
""",
        ".gitignore": """/runs/
/data/raw/
/data/processed/
__pycache__/
.pytest_cache/
.venv/
.env
.env.*
!.env.example
""",
        "configs/baseline.json": '{"seed": 42, "lr": 0.001}\n',
        "data/README.md": "# 데이터\n\n출처, 사용 조건, 버전, 분할 기준, 전처리 방법을 기록하세요.\n",
        "docs/README.md": """# 프로젝트 구조와 설계 기록

## 폴더 역할
- src/에 연구 코드를, tests/에 검증 사례를 둡니다.
- configs/에 반복 사용할 조건을 저장합니다. [기준 설정](../configs/baseline.json)
- [데이터 준비 방법](../data/README.md)에 출처와 분할 기준을 기록합니다.
- runs/에 실행별 결과를 저장하고 [주요 실험](../reports/experiments.md)에 요약합니다.

## 실행 흐름
데이터 준비 → 설정 선택 → 실행 → 평가 → 결과 기록 순으로 실제 진입점과 입출력 경로를 적으세요.

## 설계 결정
구조나 실행 방식이 바뀌면 관련 코드와 함께 이 문서를 갱신하세요.

| 날짜 | 변경 사항 | 이유 | 기존 실험에 미치는 영향 |
| --- | --- | --- | --- |
""",
        "reports/experiments.md": """# 주요 실험

| 가설 | 기준 실험 | 실행 ID | Git SHA | 지표 | 해석과 한계 | 산출물 위치 |
| --- | --- | --- | --- | --- | --- | --- |
""",
    }
    for name, body in files.items():
        with (root / name).open("x", encoding="utf-8") as output:
            output.write(body)
    print(root)


def git_env():
    import os
    return {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, "LC_ALL": "C"}


if __name__ == "__main__":
    main()
