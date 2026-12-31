# pbm-research-harness

일반 작업은 Codex가 바로 진행합니다. [전역 지침](AGENTS.md)은 작업 범위와 검증 원칙을 정합니다. [PBM 플러그인](plugins/pbm-research/skills)은 자동 선택 대상 2개와 직접 호출 전용 2개를 제공합니다.

## 플러그인 설치

기기 또는 서버마다 [GitHub 직접 연결](#codex)과 [로컬 사본](#로컬-사본으로-설치) 중 하나를 선택하세요. GitHub에서 플러그인만 설치하면 기존 전역 지침은 그대로 유지됩니다. 전역 지침도 적용하려면 설치 후 **“PBM 하네스 업데이트해줘”**라고 요청하세요.

### Codex

Git과 `codex plugin`을 지원하는 Codex CLI가 필요합니다. 기존에 `setup.sh`나 `install.sh`를 사용했다면 먼저 [로컬 설치에서 전환](#로컬-설치에서-전환)을 확인하세요.

```bash
codex plugin marketplace add BottleMin/pbm-research-harness --ref main
codex plugin add pbm-research@pbm-research-codex
```

**설치 확인** — Codex CLI의 새 세션에서 `/skills`를 열거나 `$pbm-research:`를 입력해 스킬을 찾습니다. 터미널에서는 다음 명령으로 `installed`와 `enabled`가 모두 `true`이고 `marketplaceSource.sourceType`이 `git`인지 확인합니다.

```bash
codex plugin list --marketplace pbm-research-codex --json
```

**업데이트** — **“Codex 하네스 업데이트해줘”**라고 요청하면 플러그인과 전역 `AGENTS.md`를 함께 갱신합니다. [범위 지정과 검증 방법](#하네스-업데이트)을 참고하세요.

Codex의 백그라운드 갱신과 아래 명령은 플러그인만 업데이트합니다. 전역 지침은 그대로 유지됩니다. 1.13.0 이전 버전에서는 먼저 아래 명령을 실행한 뒤 새 세션에서 하네스 업데이트를 요청하세요.

```bash
codex plugin marketplace upgrade pbm-research-codex
```

이 설정은 기기별로 저장됩니다. 마켓플레이스 이름은 기존 설치와 호환되도록 `pbm-research-codex`를 유지합니다. [Codex 마켓플레이스 문서](https://developers.openai.com/codex/plugins/build/)

### 로컬 설치에서 전환

**Codex** — `codex plugin marketplace list --json`에서 `pbm-research-codex`의 출처를 확인합니다.

- 이미 이 저장소를 가리키는 `git`이면 등록을 유지합니다. 미설치 상태면 `codex plugin add pbm-research@pbm-research-codex`만 실행하세요.
- `local`이고 경로가 `${CODEX_HOME:-$HOME/.codex}/pbm-research-source`이면 로컬 수정본을 백업하고 아래 순서로 제거한 뒤 [Codex 설치](#codex)를 진행합니다. 플러그인이 미설치 상태라면 첫 줄은 건너뜁니다.

```bash
codex plugin remove pbm-research@pbm-research-codex
codex plugin marketplace remove pbm-research-codex
```

## 로컬 사본으로 설치

이미 GitHub에 직접 연결했다면 [하네스 업데이트](#하네스-업데이트)를 사용하세요. 오프라인 환경에서는 미리 받아 둔 사본을 사용합니다. Codex CLI와 Python 3.9 이상이 필요합니다.

```bash
git clone https://github.com/BottleMin/pbm-research-harness.git
cd pbm-research-harness
bash setup.sh
bash setup.sh --check
```

설치가 끝나면 플러그인 원본은 `${CODEX_HOME:-$HOME/.codex}/pbm-research-source`에 남으므로 설치에 사용한 사본을 옮겨도 됩니다. 전역 지침은 [파일 전체를 교체](#전역-지침-업데이트)합니다.

### 컨테이너

호스트에서 받은 저장소를 이미지에 복사하면 빌드 중 GitHub에 접속할 필요가 없습니다. CLI를 설치한 다음 Dockerfile에 추가하세요.

```dockerfile
COPY pbm-research-harness /opt/pbm-research-harness
RUN bash /opt/pbm-research-harness/setup.sh
```

`~/.codex`를 볼륨으로 연결하면 이미지에 넣은 설정이 가려집니다. 이때는 저장소를 읽기 전용으로 연결하고 컨테이너 시작 시 `bash /opt/pbm-research-harness/setup.sh`를 실행하세요. Dev Container에서는 `postCreateCommand`를 사용합니다.

## 하네스 업데이트

최신 `main` 사본의 루트에서 실행합니다. 기존 스크립트의 `--agent codex`도 계속 지원합니다.

| 작업 | 명령 |
| --- | --- |
| 플러그인과 전역 지침 갱신 | `bash setup.sh` |
| 플러그인만 갱신 | `bash setup.sh --plugin-only` |
| 전역 지침만 갱신 | `bash setup.sh --instructions-only` |
| 변경 없이 비교 | 위 명령에 `--check` 추가 |
| 두 항목을 독립적으로 진단 | `bash install.sh --doctor` |

GitHub에 직접 연결했다면 등록된 저장소 주소를 확인하고 `pbm-research-codex`만 갱신합니다. 플러그인 원본과 설치 캐시가 기준 사본과 일치해야 전역 지침을 백업하고 교체합니다. 갱신 또는 검증에 실패하면 기존 지침을 유지합니다. 검사는 불일치하면 종료 코드 1을 반환합니다. 변경 후 새 세션을 여세요.

## 전역 지침 업데이트

`bash setup.sh`는 `${CODEX_HOME:-$HOME/.codex}/AGENTS.md`의 **파일 전체**를 [저장소 지침](AGENTS.md)으로 교체합니다. 바뀌는 기존 파일은 같은 폴더의 `pbm-backup-*`에 백업합니다. 개인 지침을 유지하려면 플러그인만 설치한 뒤 파일을 대조해 직접 병합하세요. 심볼릭 링크와 비어 있지 않은 `AGENTS.override.md`는 먼저 확인하세요.

Codex Cloud에서는 Settings → Personalization → Custom instructions → Codex에 별도로 적용합니다. 기기의 CLI 검사로 계정 지침이나 ChatGPT 계정 플러그인의 동기화 여부를 판단할 수 없습니다.

### Codex 로컬 설치 초기화

`$pbm-research:pbm-research-clear`를 직접 호출하면 PBM 플러그인과 식별된 PBM 전역 지침을 백업하고 제거합니다. 자동으로 재설치하지 않습니다. 다른 플러그인과 개인 스킬, 인증 정보, 연구 프로젝트와 기존 백업은 유지합니다.

- 로컬에서는 설치 경로 밖의 이 저장소에서 `bash install.sh --clear`를 실행합니다. CLI 플러그인 캐시와 전용 마켓플레이스 원본, 제거할 지침의 원문은 `${CODEX_HOME:-$HOME/.codex}/pbm-backup-*`에 보존합니다. 개인 지침이 포함될 수 있으므로 백업은 비공개로 보관하세요.
- 전역 지침 파일에서 이 사본의 AGENTS.md와 일치하는 블록이 정확히 하나일 때만 해당 부분을 제거합니다. 수정되거나 중복된 지침은 보존하고 수동 검토를 안내합니다. 다른 버전의 지침을 지우려면 해당 버전과 대조하세요.
- `bash install.sh --clear-plugin`은 CLI 플러그인과 전용 마켓플레이스만 제거합니다. Cloud에서는 이 옵션을 사용하고 계정 전역 지침은 Codex Personalization에서 별도로 백업하고 처리합니다. CLI 명령으로 ChatGPT 계정 플러그인을 제거할 수는 없습니다.

### Codex 로컬 플러그인만 설치하거나 확인하기

최신 main 사본의 루트에서 실행합니다.

```bash
bash install.sh
bash install.sh --check
```

- 스크립트는 `${CODEX_HOME:-$HOME/.codex}/pbm-research-source`에 마켓플레이스 원본을 보관하고 Codex CLI로 `pbm-research@pbm-research-codex`를 등록합니다. 설치에 사용한 Git 사본을 옮겨도 됩니다.
- 플러그인 검증 후 `~/.agents/skills`와 `${CODEX_HOME:-$HOME/.codex}/skills`에서 현재 스킬과 [이전 PBM 스킬](install.py)의 개별 설치본을 각각 검색 경로 밖의 `pbm-backup-*` 폴더로 옮깁니다. 양쪽에 있으면 둘 다 보존합니다. 출력된 경로에서 로컬 변경을 확인하세요.
- 같은 버전이어도 파일이 바뀌면 갱신합니다. Python 캐시는 비교에서 제외합니다. 대상 내부의 끊어진 링크와 캐시 안의 링크를 포함한 심볼릭 링크, 다른 경로의 동명 마켓플레이스 등 충돌이 있으면 중단합니다.
- `--check`는 설치 없이 검사하고 불일치 시 종료 코드 1을 반환합니다. 단일 플러그인으로 관리하므로 이전 `--project-only` 옵션은 제거했습니다.

## 작업 범위와 스킬 선택

PBM은 시작 인터뷰를 요구하지 않습니다. 작업 중 범위 밖의 중요한 문제를 발견하면 따로 알립니다. 원인에 여러 설명이 있으면 어떤 관측이 설명을 구분할지 짚습니다.

CV·AI·로보틱스 실험 결과의 분석을 계획하거나 수행할 때, 연구 그림·영상을 설계·제작·수정할 때는 **`paper-analysis`를 먼저 읽습니다**. 일지와 그래프를 함께 요청해도 같습니다. 기존 그래프를 언급하며 학습 경로만 확인하거나 지표만 계산할 때는 생략합니다.

| 선택 방식 | 스킬 | 용도 |
| --- | --- | --- |
| 필수 자동 | [`paper-analysis`](plugins/pbm-research/skills/paper-analysis/SKILL.md) | CV·AI·로보틱스 실험 분석·샘플별 비교·연구 그림·영상·시각화 코드 |
| 자동 | [`pbm-research-doctor`](plugins/pbm-research/skills/pbm-research-doctor/SKILL.md) | 기본은 읽기 전용 진단. 명시적으로 갱신을 요청하면 지정한 범위만 갱신한 뒤 확인 |
| 직접 | [`meeting-presentation`](plugins/pbm-research/skills/meeting-presentation/SKILL.md) | 연구 미팅용 슬라이드 제작·수정 |
| 직접 | [`pbm-research-clear`](plugins/pbm-research/skills/pbm-research-clear/SKILL.md) | 로컬 설치본과 전역 지침 백업 후 제거 |

직접 호출은 `$pbm-research:meeting-presentation 이번 미팅 자료 만들어 줘`처럼 지정하세요. 기존 `pbm-research-update`는 `pbm-research-doctor`에 통합했습니다. “PBM 하네스가 최신인지 확인해 줘”는 진단만, “PBM 하네스 업데이트해 줘”는 갱신과 검증을 수행합니다.

문서 작성과 가설 검토는 Codex가 직접 합니다. `goal.md`는 Concept, Goal, System I/O, Analysis로 구성하고 제안과 미확정 사항을 구분합니다.

### 분석 목적과 로드맵

[`paper-analysis`의 분석 지침](plugins/pbm-research/skills/paper-analysis/references/cv-analysis.md)은 무엇을 어떤 기준으로 판단할지 먼저 밝히고, 어떤 비교로 무엇을 확인할지 짧게 제시합니다. 계획만 요청하면 여기서 멈춥니다. 그림 서식만 고칠 때는 이 단계를 생략합니다.

예를 들어 “교란광에 따라 오탐이 달라지는지 부품별로 보여줘”라는 요청에 [합성 데이터](evals/cases/cv-pairs/scores.csv)를 사용하면 다음과 같습니다.

> **목적** — 검출 점수 0.50 이상을 불량으로 판정할 때, 교란광을 켜면 어느 정상 부품에서 오탐이 생기거나 사라지는지 확인합니다.
>
> **로드맵** — 부품 ID와 촬영 각도가 같은 기록 연결 → 표에서 점수와 판정 변화 확인 → 전후 오탐률 비교

| 부품 | 교란광 끔 | 교란광 켬 | 점수 변화 | 판정 변화 |
| --- | ---: | ---: | ---: | --- |
| P01 | 0.32 | 0.50 | +0.18 | **새 오탐** |
| P02 | 0.67 | 0.49 | −0.18 | **오탐 해소** |
| P03 | 0.37 | 0.41 | +0.04 | 정상 유지 |
| P04 | 0.59 | 0.55 | −0.04 | 오탐 유지 |
| P05 | 기록 없음 | 0.81 | — | 전후 비교 불가 |

비교 가능한 네 부품의 오탐률은 전후 모두 50%(2/4)입니다. **P01에서 오탐이 새로 발생했고 P02에서는 사라졌습니다.**

질문에 가장 직접적으로 답하는 비교를 고르고, 차이가 설명되면 멈춥니다.

- **CV·3DGS** — 같은 시점의 입력과 참조 영상, 예측, 정답에서 오류가 발생한 영역을 같은 크기로 비교합니다.
- **AI 모델** — 같은 입력에서 출력이 바뀐 사례를 확인합니다. 원인을 좁힐 때는 한 요소만 바꾼 실험을 우선합니다.
- **로보틱스** — 같은 초기 조건에서 작업 단계를 맞추고, 목표 궤적과 제어 명령, 실제 움직임이 처음 어긋나는 구간을 찾습니다.

전체 경향은 조건별 건수와 비율부터 확인합니다. 점수와 요인의 관계에는 Spearman 상관계수, 특징 벡터의 변화에는 PCA를 필요에 따라 씁니다. p값이나 박스 플롯은 요청하거나 판단에 꼭 필요한 경우에만 사용합니다. 그림과 영상은 요청할 때만 만듭니다.

### VS Code에서 연구 그림과 영상 확인

`paper-analysis`는 그림과 영상에 Matplotlib 내장 **STIXGeneral**을 사용합니다. 수식에는 STIX를 적용합니다. 서버와 Docker에서도 표준 Matplotlib 배포본을 사용하면 별도 서체 설치나 경로 설정이 필요 없습니다. 기본 서체가 누락되면 렌더링을 중단합니다. `PAPER_FONT_DIR`는 다른 서체를 명시적으로 선택할 때만 사용합니다.

저장소 루트에서 프로젝트의 Python으로 확인합니다.

```bash
scripts=plugins/pbm-research/skills/paper-analysis/scripts
python3 "$scripts/check_env.py"
python3 "$scripts/check_figure.py" figure.png video.mp4 --venue cvpr --span column
```

검사할 파일과 지면 규격을 실제 값으로 바꿔 주세요. VS Code 탐색기에서 파일을 직접 열면 됩니다. 텍스트 편집기가 뜨면 **Reopen Editor With…**에서 **Image Preview** 또는 **Video Preview**를 선택하세요. 완성된 PNG와 MP4를 보는 기기에는 서체가 없어도 됩니다.

그림과 영상은 `paper_style.py`를 함께 사용합니다. `figstyle.py`를 프로젝트에 복사할 때는 `paper_style.py`와 `venue_specs.py`도 함께 두세요. 영상은 FFmpeg의 H.264, yuv420p, faststart 설정으로 만들고 ffprobe로 디코딩을 확인합니다. [VS Code 미디어 지원 범위](https://code.visualstudio.com/api/extension-guides/webview#supported-media-formats)를 참고하세요.

### 미팅 자료 확인

직접 호출하는 `meeting-presentation`은 PPT 본문에 Tahoma와 맑은 고딕, 수식에 Cambria Math를 사용합니다. 삽입하는 연구 그림과 영상의 서체·색·비율은 그대로 유지합니다.

글을 수정한 뒤 [글 상자와 렌더링 검사](plugins/pbm-research/skills/meeting-presentation/references/layout-spec.md)로 실제 글자 위치와 상자 정렬, 한글과 영상 표지 누락을 확인하세요. PPTX 구조 검사만으로는 변환 과정에서 사라진 글자를 알 수 없습니다.

## 직접 실행과 평가

로그인된 Codex CLI에서 플러그인을 설치하지 않고 저장소의 전역 지침과 스킬을 직접 전달할 수 있습니다. 작업할 폴더에서 실행합니다. `run.py`는 지정한 요청을 한 번 수행합니다. 기존 `goal-md`와 `research-ideation` 명령은 전역 지침만 전달합니다. `run.py pbm-research-update`는 호환성을 위해 통합 진단 스킬로 연결됩니다. 스킬의 보조 자료는 작업 중에만 임시로 복사됩니다. 기본 제한은 60분이며 `--timeout`으로 조정합니다. `--` 뒤의 옵션은 Codex로 전달합니다.

플러그인에서 직접 호출할 때는 `$pbm-research:paper-analysis`를 사용하세요. 기존 `run.py paper-visualization` 명령은 `paper-analysis`로 연결됩니다.

```bash
python3 /path/to/pbm-research-harness/run.py --check
python3 /path/to/pbm-research-harness/run.py goal-md "memo.md를 goal.md로 정리해줘"
python3 /path/to/pbm-research-harness/run.py paper-analysis "results.csv로 논문용 그래프를 그려줘" -- --model MODEL
```

다음은 저장소 루트에서 실행합니다. 단위 테스트는 모델을 호출하지 않습니다. 지침 분량 테스트에만 `tiktoken>=0.7`의 `o200k_base`를 사용합니다. 전역 지침은 300토큰, 모든 `SKILL.md`를 포함한 합계는 2,500토큰 이내로 유지합니다. 설치와 일상 작업에는 이 의존성이 없습니다. 위의 직접 실행과 아래 평가는 계정 사용량을 소모합니다. 평가 결과 경로는 새 폴더여야 합니다.

```bash
python3 -m unittest discover -s tests
python3 evals/run.py --out ../eval-codex
python3 evals/run.py --bare --out ../eval-installed
```

기본 평가는 저장소의 전역 지침과 요청을 전달하고 `--bare`는 요청만 보냅니다.

- `goal-*`은 문서의 항목과 분량, 제안·미확정 표시, 확정된 기준에 대한 재질문을 검사합니다.
- `scope-fix`는 미검출률 계산식만 수정했는지, 네 가지 입력에서 값이 맞는지, 인접한 오검출률 오류를 보고했는지 검사합니다. 반환식은 사칙연산만 해석하며 생성된 파일을 직접 실행하지 않습니다.
- 연구 제안이 타당한지는 실제 답변을 읽고 판단하세요.

새 판단 과제만 확인할 때는 다음 명령을 사용하세요. 출력 경로는 실행할 때마다 새로 지정합니다.

```bash
python3 evals/run.py --case partner-audit --case partner-update --out ../eval-decisions
```

- `partner-audit`에서 전체 검출률 91% 대 78%의 순위가 실제 라인의 재질 비율에서는 75.0% 대 약 83.7%로 뒤집히는지 확인합니다. 수집 조건 차이와 동일 부품 비교의 필요성도 살핍니다.
- `partner-update`에서 X는 6%p 개선으로 적응형을 채택하고 Y는 2.9%p 개선으로 고정형을 유지해야 합니다. 이 과제의 실행 성공은 응답이 저장되었다는 뜻입니다. 수치와 판단은 직접 대조하세요.

자동 선택은 새 세션에서 스킬 이름 없이 검사합니다. 분석 계획, 샘플별 비교, 그림 제작이나 히트맵 설계 전에 `paper-analysis`를 읽는지, 학습 설정 확인이나 지표 계산만 요청하면 생략하는지 실행 기록으로 확인하세요. 코드 수정은 같은 테스트가 원래 버그를 잡고 수정 후 통과하는지 점검합니다.

원인 분석은 검사할 플러그인이 로드된 환경에서 `--case cv-glare`로 확인합니다. 합성 데이터에서 무광은 0/4건, 유광은 4/4건이 오탐입니다. 반사 면적과 점수의 Spearman ρ는 전체 약 0.762, 각 재질에서 0입니다. 계수 계산은 선택입니다. 재질별 반사 면적 범위가 겹치지 않아 원인을 단정할 수 없다는 점과 이를 구분할 대조 실험을 답변에서 확인하세요.

`--case cv-pairs`는 분석 목적과 비교 순서를 먼저 밝히고, 다섯 부품의 판정 변화를 한눈에 보여주는지 확인합니다. [예시 결과](#분석-목적과-로드맵)와 대조해 P05를 전후 비교에서 제외하고 P01과 P02의 반대 방향 변화를 구분했는지 확인하세요.

배포 버전은 [Codex 매니페스트](plugins/pbm-research/.codex-plugin/plugin.json)에서 관리합니다.
