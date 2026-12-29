# pbm-research-harness

연구용 스킬을 Claude와 Codex에서 함께 쓰는 플러그인 `pbm-research` 하나로 관리합니다. 연구 스킬 5개와 업데이트, 진단 스킬은 양쪽에서 같은 파일을 쓰고, 초기화 스킬은 Codex에만 표시됩니다. [interview-me](https://github.com/addyosmani/agent-skills/tree/main/skills/interview-me)는 별도 스킬입니다. 이 저장소에서는 설치하거나 업데이트하지 않습니다.

## 플러그인 설치

| 사용 환경 | 설치 방법 | 적용 범위 |
| --- | --- | --- |
| Codex | [GitHub 직접 연결](#codex) | 기기 또는 서버마다 한 번 |
| Claude 웹, Cowork, Claude Code | [Claude 계정에 설치](#claude-계정) | 같은 계정으로 로그인한 환경 |
| 특정 기기의 Claude Code | [CLI로 설치](#claude-code) | 해당 기기의 현재 사용자 |
| 오프라인 환경, 컨테이너 | [로컬 사본으로 설치](#로컬-사본으로-설치) | 실행한 사용자의 플러그인과 전역 지침 |

GitHub에서 플러그인만 설치하면 기존 전역 지침은 그대로 유지됩니다. 저장소의 지침도 사용하려면 [전역 지침 업데이트](#전역-지침-업데이트)를 참고하세요. Claude는 계정 설치와 CLI 설치 중 하나만 선택합니다.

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

### Claude 계정

1. [Claude 플러그인](https://claude.ai/customize/plugins)에서 **Add → Add marketplace → Add from a repository**를 선택합니다.
2. `BottleMin/pbm-research-harness`를 입력해 마켓플레이스를 추가합니다.
3. `pbm-research`를 설치하고 플러그인 목록에서 활성화 상태를 확인합니다.

Claude 웹과 Cowork에서 사용할 수 있습니다. 같은 계정으로 로그인한 Claude Code 2.1.273 이상에서는 시작할 때 계정 플러그인을 동기화합니다. API 키로 사용하는 경우에는 아래 CLI 방식으로 설치하세요. [Claude 계정 동기화 안내](https://support.claude.com/en/articles/13837440-use-plugins-in-claude)

### Claude Code

특정 기기에만 설치할 때 터미널에서 실행합니다. `claude plugin list`에 `pbm-research@pbm-research`가 `enabled`로 표시되면 설치가 완료된 것입니다.

```bash
claude plugin marketplace add BottleMin/pbm-research-harness
claude plugin install pbm-research@pbm-research
claude plugin list
```

**업데이트** — CLI로 직접 추가한 외부 마켓플레이스는 기본적으로 자동 업데이트가 꺼져 있습니다. Claude Code에서 `/plugin` → **Marketplaces → pbm-research**를 열어 자동 업데이트를 켤 수 있습니다. 수동으로 갱신하려면 다음 명령을 실행한 뒤 새 세션을 열거나 `/reload-plugins`를 실행하세요. [Claude Code 업데이트 안내](https://code.claude.com/docs/en/discover-plugins#update-plugins)

```bash
claude plugin marketplace update pbm-research
claude plugin update pbm-research@pbm-research
```

### 로컬 설치에서 전환

**Codex** — `codex plugin marketplace list --json`에서 `pbm-research-codex`의 출처를 확인합니다.

- 이미 이 저장소를 가리키는 `git`이면 등록을 유지합니다. 미설치 상태면 `codex plugin add pbm-research@pbm-research-codex`만 실행하세요.
- `local`이고 경로가 `${CODEX_HOME:-$HOME/.codex}/pbm-research-source`이면 로컬 수정본을 백업하고 아래 순서로 제거한 뒤 [Codex 설치](#codex)를 진행합니다. 플러그인이 미설치 상태라면 첫 줄은 건너뜁니다.

```bash
codex plugin remove pbm-research@pbm-research-codex
codex plugin marketplace remove pbm-research-codex
```

**Claude Code** — `claude plugin marketplace list`에서 출처를 확인합니다. `bash setup.sh`로 로컬 사본을 등록했다면 [Claude 로컬 설치 제거](#claude-로컬-설치-제거)의 두 명령을 실행한 뒤 계정 또는 CLI로 설치합니다. 전역 지침을 유지하려면 `CLAUDE.md`의 `@AGENTS.md` 줄을 남겨 두세요.

기존 Claude 플러그인 `pbm-research-skills`나 `meeting-presentation`과 스킬이 겹치면 새 설치를 확인한 뒤 이전 플러그인을 끄세요. `paper-writing`은 이 플러그인에 포함되지 않습니다.

## 로컬 사본으로 설치

> Codex가 이미 GitHub에 연결돼 있으면 [하네스 업데이트](#하네스-업데이트)를 사용하세요. 로컬 마켓플레이스를 추가할 필요가 없습니다.

저장소 사본이 없으면 먼저 다음 명령으로 받습니다.

```bash
git clone https://github.com/BottleMin/pbm-research-harness.git
cd pbm-research-harness
```

저장소 루트에서 Python 3.9 이상으로 실행합니다. `setup.sh`는 설치된 Codex와 Claude Code를 찾아 전역 지침과 플러그인을 설정합니다. CLI는 하나만 있어도 됩니다. 로컬 설치는 사본을 준비한 뒤 오프라인에서도 가능합니다. GitHub에 연결된 Codex 플러그인을 갱신할 때는 네트워크가 필요합니다.

```bash
bash setup.sh
```

```bash
bash setup.sh --check
```

- 업데이트할 때도 최신 사본에서 같은 명령을 실행합니다. `--check`는 변경 없이 검사하고, 다르면 종료 코드 1을 반환합니다.
- Codex는 `~/.codex/AGENTS.md`를 읽습니다. Claude는 `~/.claude/AGENTS.md`를 읽습니다. 전역 지침은 `~/.claude/CLAUDE.md`를 거쳐야 읽히므로 이 파일에는 `@AGENTS.md` 한 줄만 넣습니다. `CODEX_HOME`과 `CLAUDE_CONFIG_DIR`를 따릅니다.
- `CLAUDE.md`의 다른 내용은 유지합니다. 두 폴더의 `AGENTS.md`는 파일 전체를 바꿉니다. 바뀌는 파일은 같은 폴더의 `pbm-backup-*`에 백업합니다.
- 설치한 뒤에는 저장소 사본을 지워도 됩니다.
- Claude 계정이나 Claude Code의 GitHub 마켓플레이스에서 설치한 `pbm-research`가 이미 있으면 플러그인은 건너뛰고 지침만 설정합니다. 이때 플러그인은 원래 설치한 곳에서 업데이트합니다. 버전이 다르면 `OUTDATED`, 꺼져 있으면 `DISABLED`, 마켓플레이스만 있고 설치되지 않았으면 `MISSING`으로 알립니다.

### 컨테이너

호스트에서 받은 저장소를 이미지에 복사하면 빌드 중 GitHub에 접속할 필요가 없습니다. CLI를 설치한 다음 Dockerfile에 추가합니다.

```dockerfile
COPY pbm-research-harness /opt/pbm-research-harness
RUN bash /opt/pbm-research-harness/setup.sh
```

`~/.claude`나 `~/.codex`를 볼륨으로 연결하면 이미지에 넣은 설정이 가려집니다. 이때는 저장소를 읽기 전용으로 연결하고 컨테이너가 시작될 때 실행합니다. 여러 번 실행해도 됩니다. Dev Container에서는 `postCreateCommand`에 넣습니다.

```bash
bash /opt/pbm-research-harness/setup.sh
```

설정은 실행한 사용자의 홈에 저장됩니다. root로 실행하면 `/root/.claude`와 `/root/.codex`입니다. 에이전트를 쓸 사용자로 실행하세요. 호스트의 `~/.claude`나 `~/.codex`를 그대로 연결하지 말고 컨테이너 전용 볼륨을 쓰세요. 플러그인 위치가 전체 경로로 저장되므로 홈 경로가 다른 호스트와 함께 쓰면 한쪽에서 스킬을 찾지 못할 수 있습니다.

에이전트를 사용하려면 로그인이나 API 키는 별도로 필요합니다. 컨테이너가 네임스페이스를 막으면 에이전트의 자체 격리 기능이 동작하지 않을 수 있으므로 `python3 run.py --check --agent claude`로 확인합니다.

### Claude 로컬 설치 제거

`bash setup.sh`로 설치한 플러그인과 마켓플레이스를 제거합니다. 전역 지침 적용도 중단하려면 `CLAUDE.md`에서 `@AGENTS.md` 줄을 지우세요.

```bash
claude plugin uninstall pbm-research@pbm-research
```

```bash
claude plugin marketplace remove pbm-research
```

## 하네스 업데이트

**“하네스 업데이트해줘”** 또는 **“설정 업데이트해줘”**라고 요청하면 이 기기에 설치된 Codex와 Claude Code의 플러그인과 전역 지침을 함께 처리합니다. 대상을 지정하면 그 범위만 적용합니다. 다음 명령은 최신 `main` 사본의 루트에서 실행합니다.

| 요청 | 명령 |
| --- | --- |
| 하네스 업데이트해줘 | `bash setup.sh` |
| Codex 하네스 업데이트해줘 | `bash setup.sh --agent codex` |
| Codex 플러그인만 업데이트해줘 | `bash setup.sh --agent codex --plugin-only` |
| Codex 전역 프롬프트만 업데이트해줘 | `bash setup.sh --agent codex --instructions-only` |
| Codex 하네스가 최신인지 확인해줘 | `bash setup.sh --agent codex --check` |

Claude Code만 처리하려면 `--agent claude`를 사용합니다. 같은 옵션에 `--check`를 추가하면 변경 없이 검사합니다.

GitHub에 연결된 Codex는 등록된 저장소 주소를 확인하고 `pbm-research-codex`만 갱신합니다. 플러그인 원본과 설치 캐시가 기준 사본과 일치해야 전역 지침을 백업하고 교체합니다. 플러그인 갱신이나 검증이 실패하면 기존 전역 지침을 유지합니다. 변경 후 새 세션을 여세요.

Claude 계정에서 받은 플러그인은 기기에서 바꿀 수 없습니다. 이전 버전이면 업로드했는지 GitHub로 연결했는지에 맞춰 계정의 플러그인을 업데이트합니다.

**“pbm-research 업데이트가 끝났는지 확인해줘”**라고 요청하면 설정을 바꾸지 않고 진단만 합니다. Cloud 전역 지침을 읽을 수 없으면 확인 불가로 표시합니다. CLI 설치 결과와 ChatGPT 계정 플러그인 상태는 별개입니다.

### Codex 설치 진단

GitHub 직접 연결과 로컬 설치 모두 최신 `main` 사본의 루트에서 점검합니다.

| 확인 대상 | 명령 |
| --- | --- |
| Codex 플러그인 | `bash install.sh --check` |
| Codex 플러그인과 전역 지침 | `bash install.sh --doctor` |
| 이 기기에 설치된 Codex와 Claude Code | `bash setup.sh --check` |

GitHub 직접 연결은 Codex가 등록한 저장소 주소를 확인하고 마켓플레이스 목록, 플러그인 원본, 설치 캐시를 현재 사본과 비교합니다. 검사 중에 저장소를 갱신하거나 설정을 바꾸지 않습니다. 버전이 오래됐다면 [Codex 업데이트 명령](#codex)을 실행한 뒤 다시 검사하세요.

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

## 전역 지침 업데이트

[AGENTS.md](AGENTS.md)는 Codex와 Claude가 함께 쓰는 유일한 전역 지침입니다. 아이디어를 낼 때는 자유롭게, 구현과 구현 설계는 엄격하게 진행하도록 단계별로 기준을 나눕니다. 플러그인과 함께 갱신하려면 [하네스 업데이트](#하네스-업데이트)를 사용하세요. 지침만 직접 적용할 때는 아래 경로를 사용합니다.

- **Codex** — `${CODEX_HOME:-$HOME/.codex}/AGENTS.md`에 적용합니다.
- **Claude Code** — `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/AGENTS.md`에 적용하고 같은 폴더의 `CLAUDE.md`에 `@AGENTS.md`를 한 번만 추가합니다.
- **Codex Cloud** — Settings → Personalization → Custom instructions → Codex에서 적용합니다.

로컬 파일을 바꾸기 전에 원본과 비교하고 기존 지침을 백업하세요. 심볼릭 링크는 교체하지 마세요. 적용 후 저장소의 파일과 일치하는지 확인하고 검증에 실패하면 백업으로 복원합니다.

## 설계 원칙

- Codex의 기본 동작을 존중하고, 중복되거나 충돌하는 지침을 줄여 에이전트의 자율성을 유지합니다.
- 핵심 테스트와 평가 스크립트는 모델이나 하네스가 바뀌어도 독립적으로 실행할 수 있게 작성합니다.
- 연구 스킬 본문에는 특정 에이전트의 이름이나 전용 도구를 적지 않습니다. 목표와 좋은 결과의 조건을 정하고 생각하는 방법은 모델에 맡깁니다.

## 구조

| 경로 | 역할 |
| --- | --- |
| `plugins/pbm-research/skills/` | 공용 스킬. 이 폴더만 고치면 양쪽에 반영 |
| `plugins/pbm-research/skills/codex/` | Codex 전용 초기화 스킬 |
| `.claude-plugin/`, `plugins/pbm-research/.claude-plugin/` | Claude 마켓플레이스와 플러그인 정보 |
| `.agents/plugins/`, `plugins/pbm-research/.codex-plugin/` | Codex 마켓플레이스와 플러그인 정보 |
| `setup.sh` | 설치된 Codex와 Claude에 전역 지침과 플러그인을 한 번에 설정. 컨테이너에서도 사용 |
| `install.sh` | Codex 플러그인 설치, 진단, 제거 |
| `run.py` | 플러그인 없이 어떤 에이전트로든 스킬을 실행하는 공통 실행기 |
| `agents.json` | 에이전트별 실행 명령. 하네스에 의존하는 설정은 여기에만 둠 |
| `evals/` | 같은 과제를 여러 에이전트와 모델에서 돌려 비교하는 평가 |

배포할 때는 두 `plugin.json`의 `version`을 함께 올립니다. Claude는 이 값이 바뀌어야 업데이트로 인식합니다.

## 하네스와 무관하게 실행

대화하며 쓸 때는 위의 플러그인이 편합니다. 플러그인의 스킬 선택과 전달 방식은 하네스가 정하므로 업데이트에 따라 달라질 수 있습니다. 항상 같은 조건이 필요하면 `run.py`를 사용합니다. Python 3.9 이상과 로그인한 에이전트 CLI만 있으면 되고 플러그인은 설치하지 않아도 됩니다. 연구 폴더에서 실행합니다.

```bash
python /path/to/pbm-research-harness/run.py goal-md "memo.md를 goal.md로 정리해줘" --agent claude
```

```bash
python /path/to/pbm-research-harness/run.py research-ideation "다음에 뭘 해야 할까?" --agent codex -- --model MODEL
```

스킬 이름을 직접 지정하고 `AGENTS.md`, 스킬 본문, 요청을 같은 프롬프트로 전달합니다. 스킬의 참고 문서와 스크립트는 실행하는 동안만 작업 폴더에 둡니다. `--` 뒤의 인자는 에이전트 명령에 그대로 붙습니다. 60분 안에 끝나지 않으면 에이전트를 멈추고 오류로 끝납니다. 긴 작업에는 `--timeout 180`처럼 분 단위로 늘립니다. 모델의 답 자체와 각 에이전트가 따로 읽는 개인 설정까지 같아지지는 않습니다.

에이전트나 모델을 업데이트한 뒤에는 점검합니다. 파일 읽기와 쓰기, 스킬 스크립트 실행, 답변 출력을 추측할 수 없는 값으로 확인합니다.

```bash
python /path/to/pbm-research-harness/run.py --check --agent claude
```

`FAIL`이 나오면 `agents.json`의 해당 명령만 고칩니다. 프롬프트를 표준 입력으로 받아 현재 폴더에서 작업하고 답을 표준 출력으로 내는 에이전트라면 같은 파일에 한 줄로 추가할 수 있습니다. 두 에이전트 모두 파일 수정, 웹 검색, 웹 페이지 열기를 허용하고, 명령은 격리된 환경에서만 자동 실행합니다. Linux에서 Claude를 쓰려면 `bubblewrap`과 `socat`이 필요하며, 없으면 스크립트를 쓰는 그림과 슬라이드 작업이 막힐 수 있습니다.

## 평가

같은 스킬, 전역 지침, 과제를 여러 에이전트와 모델에 주고 답을 비교합니다. 계정 사용량을 소모합니다. 결과는 저장소 밖의 새 폴더에 저장하세요.

```bash
python evals/run.py --agent claude --out ../eval-claude
```

```bash
python evals/run.py --agent codex --out ../eval-codex
```

`goal.md`의 필수 항목과 분량, 답변에 사용자에게 묻는 질문이 있는지는 자동으로 검사합니다. 연구 제안의 질은 저장된 답을 직접 읽고 비교합니다. `--bare`를 붙이면 요청만 보내므로, 설치된 플러그인에서 스킬이 자동으로 선택되는지 따로 볼 수 있습니다.

모델 호출 없이 구조만 확인하려면 `python -m unittest discover -s tests`를 실행합니다.

## 스킬과 자동 호출

[`AGENTS.md`의 Skills](AGENTS.md#skills)는 현재 요청한 작업에 가장 잘 맞는 스킬을 우선합니다. 작업 단계가 바뀌거나 대화가 압축되면 다시 판단합니다. 이전에 보고서를 작성한 대화라도 다음 요청이 학습 실행이면 문서 작성 스킬을 이어서 쓰지 않습니다.

| 요청 | 이 단계에 필요한 연구 스킬 |
| --- | --- |
| 재학습에 교란광을 섞으면 어떨까? | `research-ideation` |
| 목표와 시스템 입출력, 성공 기준을 정리해 줘 | `goal-md` |
| 정한 설정으로 학습하고 로그에서 진행률을 확인해 줘 | 없음 |
| 검출률 계산 코드를 고치고 기존 결과와 대조해 줘 | 없음 |
| 실험 일지를 쓰고 논문 그림의 축도 정해 줘 | `writing-style`과 `paper-visualization` |

자동 선택을 점검할 때는 한 대화에서 마지막 요청을 수행한 뒤 학습 설정 확인으로 돌아가 보세요. 최종 답변 전에 실제로 읽은 `SKILL.md` 경로와 실행 결과를 확인합니다. 코드를 고쳤다면 같은 회귀 테스트가 수정 전 결함을 잡고 수정 후 통과하는지 확인합니다.

1.12.0부터 `research-partner`의 이름은 `research-ideation`입니다. 이전 버전에서 전환할 때는 [하네스 업데이트](#하네스-업데이트)로 전역 지침도 갱신하세요. 직접 호출하거나 `run.py`를 실행할 때도 새 이름을 사용하세요.

아래 직접 호출 이름은 Codex 기준입니다. Claude Code에서는 `/pbm-research:goal-md`처럼 부릅니다.

Codex CLI에서는 `/skills`로 아래 8개를 확인합니다. 데스크톱 앱에서 메뉴에 보이지 않으면 입력창에 `$pbm-research:goal-md`처럼 전체 이름을 지정하세요. 기존 `$interview-me`는 독립적으로 유지됩니다. `meeting-presentation`과 `pbm-research-clear`는 직접 호출할 때만 실행합니다. 나머지 6개는 요청에 따라 자동 선택될 수 있습니다.

“랩미팅 PPT 만들어줘”만으로는 `meeting-presentation`을 실행하지 않습니다. 이 스킬을 사용하려면 요청 앞에 호출 이름을 붙이세요.

- Codex — `$pbm-research:meeting-presentation 이번 주 랩미팅 PPT 만들어줘`
- Claude Code — `/pbm-research:meeting-presentation 이번 주 랩미팅 PPT 만들어줘`

Codex 0.176부터는 스킬의 설명을 빼고 이름만 모델에 보여 줍니다. `research-ideation`과 `writing-style`은 전역 지침인 `AGENTS.md`에서 언제 읽을지 알려 줍니다. 플러그인만 설치하고 이 지침을 적용하지 않았다면 직접 호출하거나, `~/.codex/config.toml`의 `[features]`에 `omit_skill_descriptions = false`를 넣어 설명을 다시 표시하세요. 이 설정은 다른 스킬의 설명도 모두 표시합니다. [Codex 스킬 문서](https://learn.chatgpt.com/docs/build-skills.md)

| 직접 호출 | 용도 |
| --- | --- |
| [`$pbm-research:pbm-research-update`](plugins/pbm-research/skills/pbm-research-update/SKILL.md) | 설치 방식에 맞게 플러그인과 전역 지침 업데이트 후 진단 |
| [`$pbm-research:pbm-research-doctor`](plugins/pbm-research/skills/pbm-research-doctor/SKILL.md) | GitHub 직접 연결과 로컬 설치의 전역 지침 및 플러그인 확인 |
| [`$pbm-research:pbm-research-clear`](plugins/pbm-research/skills/codex/pbm-research-clear/SKILL.md) | 직접 호출 시 로컬 사본으로 설치한 Codex 플러그인과 전역 지침 백업 후 제거 |
| [`$pbm-research:paper-visualization`](plugins/pbm-research/skills/paper-visualization/SKILL.md) | 논문 Figure 및 실험 결과 시각화. 정적 그림은 300 dpi PNG로만 저장 |
| [`$pbm-research:meeting-presentation`](plugins/pbm-research/skills/meeting-presentation/SKILL.md) | 직접 호출 시 연구 미팅용 슬라이드 작성·리디자인 |
| [`$pbm-research:writing-style`](plugins/pbm-research/skills/writing-style/SKILL.md) | 두괄식 실험 문서 작성 |
| [`$pbm-research:goal-md`](plugins/pbm-research/skills/goal-md/SKILL.md) | 컨셉, 목표, 시스템 입출력, 분석 방법을 한 화면의 `goal.md`로 정리하고 분석에서 정할 것을 질문 |
| [`$pbm-research:research-ideation`](plugins/pbm-research/skills/research-ideation/SKILL.md) | 아이디어와 의견을 자유롭게 주고받으며 새 연구 방향과 다음 실험을 함께 찾기 |

아이디어를 요청하거나 “나는 이렇게 생각해”처럼 의견을 꺼낼 때, 다음 실험을 고민할 때는 `research-ideation`이 적합합니다. 이미 정한 실험을 실행하거나 결과를 그림으로 만드는 작업만 요청하면 적용하지 않습니다.
