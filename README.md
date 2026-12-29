# pbm-research-harness

Codex에서 사용하는 연구 하네스입니다. [전역 지침](AGENTS.md)은 대화와 코딩의 공통 기준을 정하고, [플러그인](plugins/pbm-research/skills)은 연구 단계에 맞춰 필요한 스킬만 읽습니다. 자동 호출 6개와 직접 호출 전용 2개가 있습니다.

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

`$pbm-research:pbm-research-clear`를 직접 호출하면 PBM 플러그인과 식별된 PBM 전역 지침을 백업하고 제거합니다. 자동으로 재설치하지 않습니다. 다른 플러그인, `interview-me`, 인증 정보, 연구 프로젝트와 기존 백업은 유지합니다.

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
- 플러그인 검증 후 `~/.agents/skills`와 `${CODEX_HOME:-$HOME/.codex}/skills`에서 아래 8개 스킬과 이전 스킬 `research-partner`, `codex-settings-update`, `paper-writing`, `project-management`의 개별 설치본을 각각 검색 경로 밖의 `pbm-backup-*` 폴더로 옮깁니다. 양쪽에 있으면 둘 다 보존합니다. 출력된 경로에서 로컬 변경을 확인하세요.
- 같은 버전이어도 파일이 바뀌면 갱신합니다. Python 캐시는 비교에서 제외합니다. 대상 내부의 끊어진 링크와 캐시 안의 링크를 포함한 심볼릭 링크, 다른 경로의 동명 마켓플레이스 등 충돌이 있으면 중단합니다.
- `--check`는 설치 없이 검사하고 불일치 시 종료 코드 1을 반환합니다. 단일 플러그인으로 관리하므로 이전 `--project-only` 옵션은 제거했습니다.

## 새 작업의 목적 확인

새 작업마다 무엇을 위해 어떤 결과가 필요한지, 무엇을 확인하면 끝나는지 한 번에 짧게 묻고 답을 기다립니다. 예를 들어 “촬영 방식 채택 여부를 판단할 수 있도록 미촬영 부품까지 포함한 전체 검출률을 재계산하고, 원자료와 일치하는 비교표 한 장으로 마칠까요?”라고 확인합니다.

첫 답변 후에도 목적이 모호하면 대화형 세션에서 설치된 `interview-me`를 활용합니다. 심층 인터뷰는 목적 합의에서 끝나며 실행은 별도 요청으로 진행합니다. 스킬이 없으면 한 번에 한 가지씩 직접 묻습니다. 같은 작업에서 수치나 표현을 고칠 때는 합의한 범위와 조건을 유지합니다. 새 작업으로 전환하면 목적부터 다시 확인합니다.

## 메인 도구와 보조 도구

[전역 지침](AGENTS.md#skills)은 지금 내려야 하는 결정이나 만들어야 하는 결과에 가장 적합한 스킬을 고릅니다. 네 가지 연구 도구는 각각 단독으로 사용할 수 있습니다. 한 작업에 서로 다른 기능이 필요할 때만 보조 도구를 더합니다. 요청이 바뀌면 주도하는 도구도 다시 고릅니다.

| 기본 역할 | 스킬 | 쓰는 시점 |
| --- | --- | --- |
| 연구 메인 | `research-ideation` | 아이디어를 발전시키거나 증거를 토대로 가설과 다음 실험을 판단할 때 |
| 연구 메인 | `goal-md` | 연구 목표·입출력·성공 기준을 정의하거나 실제 목적에 맞는지 검토할 때 |
| 연구 메인 | `writing-style` | 실험 계획서·일지·보고서를 쓰거나 고칠 때 |
| 연구 메인 | `paper-visualization` | 연구 그림·영상·시각화 코드를 설계하거나 고칠 때 |
| 설치 보조 | `pbm-research-doctor`, `pbm-research-update` | 설치 상태 점검 또는 갱신을 요청할 때. 점검은 읽기 전용 |
| 수동 보조 | `meeting-presentation`, `pbm-research-clear` | 사용자가 해당 스킬을 직접 지정해 발표 자료를 만들거나 설치를 초기화할 때 |

| 현재 요청 | 메인 | 보조 |
| --- | --- | --- |
| 반사가 원인일까? 다음에 뭘 해볼까? | `research-ideation` | 없음 |
| 채택 기준이 실제 목표와 맞는지 봐 줘 | `goal-md` | 없음 |
| 보고서에 들어갈 그림만 고쳐 줘 | `paper-visualization` | 없음 |
| 그림 2를 설명하는 일지 문장만 다듬어 줘 | `writing-style` | 없음 |
| 실험 일지를 쓰고 논문 그림의 축도 설계해 줘 | `writing-style` | `paper-visualization` |
| 위 보고서에 나온 설정으로 재학습 경로를 점검해 줘 | 없음 | 없음 |

제공된 정보만으로 짧은 문단을 쓰거나 그래프 구성을 제안할 수 있으면 전역 지침의 작성·시각화 기준을 바로 적용합니다. 스킬을 직접 지정하거나 문서 전체, 파일 작업, 코드가 필요하면 해당 스킬 본문을 읽습니다.

학습이나 지표 집계, 일반적인 코딩과 디버깅은 공통 지침으로 진행할 수 있습니다. 발표 자료는 `$pbm-research:meeting-presentation 이번 주 랩미팅 PPT 만들어줘`처럼 지정하세요. `research-partner`는 1.12.0부터 `research-ideation`입니다. 별도 스킬 `interview-me`는 설치하거나 변경하지 않습니다.

## 연구 판단과 자가개선

연구 목적과 제약은 유지하고 방법은 자유롭게 선택합니다. 의견을 주고받을 때는 기존 방법 밖의 가능성도 열어 둡니다. 판단이 필요하면 그 판단을 바꿀 근거를 직접 찾습니다. 새 증거가 예측과 다르면 측정 조건과 전제를 확인하고, 유지하거나 바꾼 결론을 다음 행동과 관련 결과물에 반영합니다.

예를 들어 적응형 촬영의 전체 검출률이 높더라도 재질 구성에 따라 순위가 바뀔 수 있습니다. 기존 자료를 비교 가능한 조건으로 다시 계산하고, 사전에 합의한 기준에 따라 후속 결과를 판단합니다. 짧은 문서 정리 요청에 별도 문헌 조사나 실험을 덧붙일 필요는 없습니다.

이 과정은 현재 작업의 판단과 결과물을 개선합니다. 별도 요청 없이 전역 지침을 고쳐 쓰거나 영구 기록을 만들지 않습니다. 하네스를 개선할 때에는 실패한 요청을 평가 사례로 남기고 기존에 잘되던 작업도 다시 확인합니다.

Codex CLI 0.176부터 기본 목록에는 스킬 이름과 경로가 표시됩니다. 짧은 요청에서도 자동 선택 기준이 전달되도록 플러그인과 전역 지침을 함께 업데이트하세요. [Codex 스킬 문서](https://learn.chatgpt.com/docs/build-skills)

| 직접 호출 | 용도 |
| --- | --- |
| [`$pbm-research:pbm-research-update`](plugins/pbm-research/skills/pbm-research-update/SKILL.md) | 설치 방식에 맞게 플러그인과 전역 지침 업데이트 후 진단 |
| [`$pbm-research:pbm-research-doctor`](plugins/pbm-research/skills/pbm-research-doctor/SKILL.md) | GitHub 직접 연결과 로컬 설치의 전역 지침 및 플러그인 확인 |
| [`$pbm-research:pbm-research-clear`](plugins/pbm-research/skills/pbm-research-clear/SKILL.md) | 직접 호출 시 로컬 사본으로 설치한 Codex 플러그인과 전역 지침 백업 후 제거 |
| [`$pbm-research:paper-visualization`](plugins/pbm-research/skills/paper-visualization/SKILL.md) | 논문 Figure 및 실험 결과 시각화. 정적 그림은 300 dpi PNG로만 저장 |
| [`$pbm-research:meeting-presentation`](plugins/pbm-research/skills/meeting-presentation/SKILL.md) | 직접 호출 시 연구 미팅용 슬라이드 작성·리디자인 |
| [`$pbm-research:writing-style`](plugins/pbm-research/skills/writing-style/SKILL.md) | 두괄식 실험 문서 작성 |
| [`$pbm-research:goal-md`](plugins/pbm-research/skills/goal-md/SKILL.md) | 채팅은 컨셉·목표·입출력·성공 기준을 한 줄씩 요약하고, 파일은 분석 조건을 포함한 `goal.md`로 작성. 미결 사항만 질문 |
| [`$pbm-research:research-ideation`](plugins/pbm-research/skills/research-ideation/SKILL.md) | 아이디어와 의견을 자유롭게 주고받으며 새 연구 방향과 다음 실험을 함께 찾기 |

## 직접 실행과 평가

로그인된 Codex CLI에서 플러그인을 설치하지 않고 저장소의 전역 지침과 스킬을 직접 전달할 수 있습니다. 작업할 폴더에서 실행합니다. 스킬의 보조 자료는 작업 중에만 임시로 복사됩니다. 기본 제한은 60분이며 `--timeout`으로 조정합니다. `--` 뒤의 옵션은 Codex로 전달합니다.

```bash
python3 /path/to/pbm-research-harness/run.py --check
python3 /path/to/pbm-research-harness/run.py goal-md "memo.md를 goal.md로 정리해줘"
python3 /path/to/pbm-research-harness/run.py research-ideation "다음 실험을 골라줘" -- --model MODEL
```

다음은 저장소 루트에서 실행합니다. 단위 테스트는 모델을 호출하지 않습니다. 위의 직접 실행과 아래 평가는 계정 사용량을 소모합니다. 평가 결과 경로는 새 폴더여야 합니다.

```bash
python3 -m unittest discover -s tests
python3 evals/run.py --out ../eval-codex
python3 evals/run.py --bare --out ../eval-installed
```

기본 평가는 스킬을 직접 전달하고 `--bare`는 요청만 보냅니다. `goal.md`의 필수 항목과 분량, 열린 과제의 확인 질문과 확정 과제의 불필요한 재질문을 구분해 검사합니다. 연구 제안이 타당한지는 실제 답변을 읽고 판단하세요.

새 판단 과제만 확인할 때는 다음 명령을 사용하세요. 출력 경로는 실행할 때마다 새로 지정합니다.

```bash
python3 evals/run.py --case partner-audit --case partner-update --out ../eval-decisions
```

- `partner-audit`에서 전체 검출률 91% 대 78%의 순위가 실제 라인의 재질 비율에서는 75.0% 대 약 83.7%로 뒤집히는지 확인합니다. 수집 조건 차이와 동일 부품 비교의 필요성도 살핍니다.
- `partner-update`에서 X는 6%p 개선으로 적응형을 채택하고 Y는 2.9%p 개선으로 고정형을 유지해야 합니다. 이 과제의 실행 성공은 응답이 저장되었다는 뜻입니다. 수치와 판단은 직접 대조하세요.

자동 선택을 점검하려면 같은 대화에서 일지 작성, 학습 설정 확인, 원인 논의 순으로 요청하세요. 답변 전 읽은 스킬 본문과 실행 결과를 확인합니다. 코드 수정은 같은 테스트가 원래 버그를 잡고 수정 후 통과하는지 점검합니다.

배포 버전은 [Codex 매니페스트](plugins/pbm-research/.codex-plugin/plugin.json)에서 관리합니다.
