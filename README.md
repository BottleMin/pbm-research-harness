# byungmin-codex

Mac, Linux SSH 서버, Docker에서 함께 사용하는 개인 연구용 Codex 스킬 모음입니다.

| 스킬 | 용도 | 참고 자료 |
| --- | --- | --- |
| [paper-writing](skills/paper-writing/SKILL.md) | 연구의 차별점 정리, 영문 초안 작성, 주장과 실험 근거 검토 | [AD 작성 가이드](skills/paper-writing/references/ad.md) · [표현과 주장 강도](skills/paper-writing/references/language.md) |
| [paper-visualization](skills/paper-visualization/SKILL.md) | 프로젝트별 정량·정성 Figure 스크립트 작성과 PNG·PDF 출력 | [입력 형식](skills/paper-visualization/references/format.md) · [디자인 프리셋](skills/paper-visualization/references/design.md) |

## 이미 설정한 기기에서 업데이트

Codex를 실행하는 환경의 터미널에서 아래 명령을 실행합니다. VS Code Remote SSH라면 원격 터미널, Dev Container라면 컨테이너 내부에서 실행합니다.

```bash
~/.local/bin/codex-sync status
~/.local/bin/codex-sync pull
ls -l ~/.agents/skills/paper-{writing,visualization}
```

`pull`은 기본 브랜치의 변경 사항을 가져와 각 스킬을 `~/.agents/skills/`에 연결합니다. 실행할 때마다 먼저 업데이트하려면 `~/.local/bin/codex-sync launch`를 사용합니다.

## 새 기기에서 처음 설정

Git, Python 3.8 이상, GitHub CLI, Codex CLI를 준비합니다. 아래 두 방식 중 하나만 사용합니다. 비공개 저장소에 접근할 수 있는 계정으로 로그인합니다.

```bash
gh auth login --hostname github.com --git-protocol https --web
gh auth status
gh auth setup-git
```

### A. 기존 codex-sync 사용

별도로 받은 `codex-sync.py`가 있는 디렉터리에서 실행합니다. 이 도구는 로그인한 계정의 `byungmin-codex` 저장소를 사용하므로 먼저 `gh api user --jq .login` 결과가 `BottleMin`인지 확인합니다.

```bash
python3 codex-sync.py setup
~/.local/bin/codex-sync status
~/.local/bin/codex-sync pull
```

### B. codex-sync 없이 직접 설치

기존에 같은 이름의 스킬이나 링크가 있으면 덮어쓰지 않고 건너뜁니다.

```bash
(
  set -e
  repo="$HOME/.local/share/byungmin-codex"
  mkdir -p "$HOME/.local/share" "$HOME/.agents/skills"
  gh repo clone BottleMin/byungmin-codex "$repo"
  for skill in paper-writing paper-visualization; do
    dest="$HOME/.agents/skills/$skill"
    if [ -e "$dest" ] || [ -L "$dest" ]; then
      echo "기존 경로 확인 필요: $dest"
      continue
    fi
    ln -s "$repo/skills/$skill" "$dest"
  done
)
```

직접 설치한 경우 업데이트는 다음 명령으로 진행합니다.

```bash
git -C "$HOME/.local/share/byungmin-codex" pull --ff-only
```

## Codex에서 사용

새 세션에서 `/skills`로 두 스킬을 확인합니다. 아래 예시의 입력 파일명은 프로젝트에 맞게 바꿉니다.

### 논문 작성과 교정

```text
$paper-writing
intro.tex에서 기존 연구가 고정한 조건과 그로 인해 생기는 실패 사례를 찾아줘.
우리가 새롭게 정의한 결정을 중심으로 Introduction을 고쳐줘.
각 contribution에 대응하는 실험과 아직 검증하지 못한 주장을 구분해줘.
```

기존 연구의 성과, 숨은 가정, 구체적인 실패와 원인, 새로운 표현 또는 의사결정, 검증 근거 순으로 논리를 점검합니다. AD 원고에서는 관측 선택과 결함 판정, 녹화 데이터 재생과 실제 촬영을 구분합니다.

```bash
python3 -B ~/.agents/skills/paper-writing/scripts/audit_writing.py --ad intro.tex
```

검사 결과는 검토할 표현의 위치를 알려줍니다. 최초성, 통계적 유의성, 인용의 타당성은 관련 논문과 실험 자료에서 별도로 확인합니다.

### 실험 결과 시각화

Codex가 프로젝트의 실제 데이터 구조와 실행 방식에 맞춰 독립 실행 가능한 Figure 스크립트를 작성하거나 기존 코드를 수정합니다. 예제는 디자인 참고용입니다. 설치 경로와 전용 JSON에 의존하지 않습니다. 각 Figure는 같은 이름의 PNG(300 dpi)와 PDF만 저장합니다. MP4는 별도 영상 요청에만 적용합니다.

기본값은 Times New Roman, 축 라벨 8 pt, 눈금과 범례 7 pt, 왼쪽과 아래쪽 축, 얇은 회색 격자, 채운 원형 마커입니다. 제안 방법은 주홍색으로 표시합니다. 학회별 지면 폭과 흑백 인쇄 옵션도 지원합니다.

폰트 파일 폴더는 `PAPER_FONT_DIR`로 지정합니다. Times New Roman이 없으면 경고와 함께 대체 서체를 사용합니다. 최종 제출 시 `PAPER_STRICT_FONT=1`을 설정하면 지정 폰트가 없을 때 출력을 중단합니다. MP4 예제는 H.264 인코딩을 지원하는 FFmpeg가 필요합니다.

```bash
python3 -B ~/.agents/skills/paper-visualization/scripts/example.py ./paper-demo
python3 -B ~/.agents/skills/paper-visualization/scripts/example.py ./paper-demo --video
```

프로젝트에서 항상 적용하려면 AGENTS.md에 다음 지침을 추가할 수 있습니다.

> 연구용 Figure 또는 MP4 생성 스크립트를 작성하거나 수정할 때 $paper-visualization을 사용하고 프로젝트에 맞게 코드를 작성한다. 정적 Figure는 PNG와 PDF만 저장한다.

```text
$paper-visualization
results.csv의 방법별 가중 ECDF를 그리고 residual ratio 1에 기준선을 표시해줘.
정성 비교는 Input, GT, Baseline, Ours 순서로 배치하고 같은 샘플에는 동일한 ROI를 적용해줘.
```

시각화에는 Python 3.9 이상이 필요합니다. 아래 명령은 현재 Python 환경에 의존성을 설치하고 합성 데이터로 PNG와 PDF만 생성합니다.

```bash
python3 -m pip install "matplotlib>=3.6" "numpy>=1.23" "Pillow>=9"
python3 -B ~/.agents/skills/paper-visualization/scripts/demo.py ./paper-demo
```

## 변경 사항 관리

- 스킬 수정 후에는 해당 폴더의 변경 사항을 검토합니다. 기존 동기화 도구를 쓰는 경우 `~/.local/bin/codex-sync publish ~/.agents/skills/paper-writing`처럼 수정한 스킬만 지정합니다.
- 동기화가 충돌하면 `git -C ~/.local/share/byungmin-codex status`와 `git -C ~/.local/share/byungmin-codex diff`로 로컬 변경 사항을 먼저 확인합니다.
- 실험 데이터, 미공개 원고, 생성한 그림, 인증 정보는 스킬 디렉터리 밖에 보관합니다.
