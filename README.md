# byungmin-codex

Mac, Linux SSH 서버, Dev Container에서 사용하는 개인 Codex 설정을 정리합니다.

| 구분 | 항목 | 설정 방법 |
| --- | --- | --- |
| [개인 저장소 스킬](#개인-저장소-스킬) | `paper-writing`, `paper-visualization` | 이 저장소의 [skills/](skills/)에서 복사 |
| [외부 스킬](#외부-스킬) | `interview-me` | 원작자의 GitHub 저장소에서 개별 설치 |
| [글로벌 프롬프트](#글로벌-프롬프트) | 모든 프로젝트에 적용할 작업 원칙 | Codex 홈의 `AGENTS.md`에 작성 |

## 개인 저장소 스킬

| 스킬 | 용도 | 참고 자료 |
| --- | --- | --- |
| [paper-writing](skills/paper-writing/SKILL.md) | 연구의 차별점 정리, 영문 초안 작성, 주장과 실험 근거 검토 | [AD 작성 가이드](skills/paper-writing/references/ad.md) · [표현과 주장 강도](skills/paper-writing/references/language.md) |
| [paper-visualization](skills/paper-visualization/SKILL.md) | 프로젝트별 정량·정성 Figure 스크립트 작성과 PNG·PDF 출력 | [입력 형식](skills/paper-visualization/references/format.md) · [디자인 프리셋](skills/paper-visualization/references/design.md) |

Codex를 실행하는 환경에서 아래 명령을 실행합니다. Remote SSH에서는 원격 터미널, Dev Container에서는 컨테이너 내부를 사용합니다. Git과 GitHub CLI가 필요합니다.

### 설치 및 업데이트

**처음 설치할 때와 업데이트할 때 모두 아래 블록을 실행합니다.** 저장소를 내려받고 두 스킬의 전체 폴더를 `~/.agents/skills/`에 복사합니다. 설치 후에는 저장소와 독립적으로 동작합니다.

기존 설치 경로가 이 저장소를 가리키는 심볼릭 링크라면 링크만 해제하고 실제 폴더로 교체합니다. 다른 위치를 가리키거나 끊어진 링크가 있으면 중단합니다. 기존 폴더의 내용이 다르면 백업 경로를 출력하고 새 복사본을 설치합니다. 로컬 수정 사항은 자동 병합되지 않습니다.

```bash
(
  set -eu
  repo="$HOME/.local/share/byungmin-codex"
  target="$HOME/.agents/skills"
  mkdir -p "$HOME/.local/share" "$target"

  if [ -d "$repo/.git" ]; then
    git -C "$repo" pull --ff-only
  else
    gh repo clone BottleMin/byungmin-codex "$repo"
  fi

  for skill in paper-writing paper-visualization; do
    src="$repo/skills/$skill"
    dest="$target/$skill"
    test -f "$src/SKILL.md"
    if [ -L "$src" ] || [ -n "$(find "$src" -type l -print)" ]; then
      echo "원본에 링크가 있어 중단합니다. $src" >&2
      exit 1
    fi
    if [ -L "$dest" ]; then
      if ! [ "$dest" -ef "$src" ]; then
        echo "다른 위치를 가리키는 링크입니다. $dest" >&2
        exit 1
      fi
    elif [ -d "$dest" ] && [ -z "$(find "$dest" -type l -print)" ] && diff -qr "$src" "$dest" >/dev/null; then
      echo "이미 최신입니다. $skill"
      continue
    fi

    stage=$(mktemp -d "$HOME/.agents/copy-$skill.XXXXXX")
    cp -R "$src" "$stage/new"
    diff -qr "$src" "$stage/new"
    if [ -L "$dest" ]; then
      unlink "$dest"
    elif [ -e "$dest" ]; then
      mv "$dest" "$stage/previous"
      echo "기존 설치본 백업 위치 $stage/previous"
    fi
    mv "$stage/new" "$dest"
    if [ ! -e "$stage/previous" ]; then rmdir "$stage"; fi
    test ! -L "$dest"
    test -f "$dest/SKILL.md"
    echo "복사 완료 $dest"
  done
)
```

### 설치 확인

```bash
ls -ld "$HOME/.agents/skills/paper-writing" "$HOME/.agents/skills/paper-visualization"
```

두 줄 모두 권한 표시가 `d`로 시작하면 실제 디렉터리입니다. 저장소에서 `git pull`만 실행하면 설치본은 그대로 유지됩니다. 기존 링크 방식의 `codex-sync pull`과 `launch` 대신 위 복사 블록을 사용합니다.

### 사용 예시

새 세션에서 `/skills`로 두 스킬을 확인합니다. 아래 예시의 입력 파일명은 프로젝트에 맞게 바꿉니다.

#### 논문 작성과 교정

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

#### 실험 결과 시각화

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

### 변경 사항 관리

- 스킬을 수정할 때는 `~/.local/share/byungmin-codex/skills/` 아래 원본을 편집하고 변경 사항을 검토한 뒤 Git으로 커밋하고 푸시합니다. 각 기기에서 위 복사 블록을 다시 실행합니다.
- 동기화가 충돌하면 `git -C ~/.local/share/byungmin-codex status`와 `git -C ~/.local/share/byungmin-codex diff`로 로컬 변경 사항을 먼저 확인합니다.
- 실험 데이터, 미공개 원고, 생성한 그림, 인증 정보는 스킬 디렉터리 밖에 보관합니다.

## 외부 스킬

외부 스킬은 이 저장소에 복사하지 않고 출처, 용도, 설치 요청 문구를 기록합니다.

### [interview-me](https://github.com/addyosmani/agent-skills/tree/main/skills/interview-me)

질문을 하나씩 주고받으며 작업 목표와 요구사항을 구체화하는 스킬입니다. 설치하려면 Codex에 아래 문장을 입력하세요.

> Addy Osmani의 `interview-me` 스킬을 설치해 줘. (https://github.com/addyosmani/agent-skills / `interview-me`)

## 글로벌 프롬프트

모든 프로젝트에서 지킬 작업 원칙은 `~/.codex/AGENTS.md`에 작성합니다. `CODEX_HOME`을 지정했다면 `$CODEX_HOME/AGENTS.md`를 사용합니다. 특정 프로젝트의 실행 명령, 데이터 경로, 평가 규칙은 해당 프로젝트의 `AGENTS.md`에 둡니다.

### 구성 예시

현재 사용하는 연구·개발 지침을 여섯 가지 원칙으로 요약했습니다.

```markdown
# 연구 및 개발 원칙

- 자율성 — 먼저 자료와 코드를 조사하고, 결과에 큰 영향을 주는 결정이나 진행을 막는 문제만 질문한다.
- 실행과 검증 — 완료 기준을 정하고 구현부터 실행, 오류 수정, 결과 확인까지 수행한다.
- 엔지니어링 — 기존 관례를 따르고 요구사항을 충족하는 가장 단순한 구현을 선택한다.
- 연구 신뢰성 — 데이터 누수와 비교 조건을 점검하고 실험 설정, 시드, 의존성을 기록한다. 관측 결과와 가설을 구분한다.
- 과학적 시각화 — 연구 질문에 맞는 그래프를 선택하고 단위, 축척, 색상을 일관되게 사용한다. 변동성과 불확실성을 충실히 표시한다.
- 소통 — 결과와 근거를 먼저 제시하고 가정, 미검증 항목, 한계를 간결하게 밝힌다.
```

### 적용 및 확인

1. Codex를 실행할 환경에서 아래 명령으로 글로벌 지침 파일을 엽니다.
2. 기존 지침을 확인하고 필요한 원칙을 추가하거나 수정합니다.
3. 새 Codex 세션에서 “현재 적용 중인 글로벌 지침과 프로젝트 지침을 구분해서 요약해 줘”라고 요청합니다.

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}"
nano "${CODEX_HOME:-$HOME/.codex}/AGENTS.md"
```

적용 순서와 예외는 [Codex 공식 AGENTS.md 가이드](https://developers.openai.com/codex/guides/agents-md/)에서 확인할 수 있습니다.
