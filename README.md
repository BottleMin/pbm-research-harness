# pbm-research-codex

Mac, Linux SSH 서버, Dev Container에서 공통으로 사용하는 Codex 전역 프롬프트와 스킬 모음입니다.

## 기기별 최초 설치

비공개 저장소에 접근 가능한 GitHub 계정으로 로그인하고 기기마다 한 번 아래와 같이 요청합니다.

```text
https://github.com/BottleMin/pbm-research-codex 의 최신 main에서 skills/codex-settings-update를 설치하고 해당 SKILL.md에 따라 전역 지침과 스킬을 업데이트해 줘.
```

## 이후 업데이트

새 세션에서 **“Codex 설정 업데이트해줘”**라고 요청합니다. 자동 선택되지 않으면 `$codex-settings-update`를 입력하세요. [업데이트 절차](skills/codex-settings-update/SKILL.md)는 매번 최신 main을 확인합니다.

- 로컬 Codex에서는 [AGENTS.md](AGENTS.md)를 `${CODEX_HOME:-$HOME/.codex}/AGENTS.md`와 비교합니다. 링크는 보류하고 변경본은 고유한 경로에 백업한 뒤 교체합니다. 설치 후 검증하고 실패하면 복원합니다.
- Codex Cloud에서는 개인 설정에서 전역 지침을 관리합니다. 편집 도구가 없으면 Settings → Personalization → Custom instructions → Codex에서 직접 적용합니다.
- 이 저장소의 스킬 7개와 외부 스킬 `interview-me`를 확인합니다. 기존 설치 위치를 유지하며 중복과 심볼릭 링크는 보류합니다.
- 저장소에 포함된 스킬만 설치할 때는 최신 사본에서 `bash install.sh`를 실행합니다. `--check`는 검사만 수행하고 `--project-only`는 프로젝트 관리 스킬만 설치합니다.

설치본 비교 시 Python 캐시(`__pycache__`, `*.pyc`, `*.pyo`)는 무시합니다. 스킬 폴더 자체나 내부에 심볼릭 링크가 있으면 캐시 안의 링크도 포함해 해당 스킬을 보류합니다. 이 경우 설치 스크립트는 나머지 스킬을 처리한 뒤 종료 코드 1을 반환합니다.

## 자동 호출

`project-management`는 `$project-management`로 직접 호출한 작업에만 적용합니다. 일반 작업에는 이 스킬의 구조 선택 질문, Git 초기화, 완료 질문을 적용하지 않습니다. 나머지 스킬은 요청에 따라 자동으로 선택될 수 있습니다.

## 스킬

| 스킬 | 용도 |
| --- | --- |
| [codex-settings-update](skills/codex-settings-update/SKILL.md) | 현재 기기의 Codex 설정과 스킬 업데이트 |
| [paper-writing](skills/paper-writing/SKILL.md) | 논문 작성 및 교정 |
| [paper-visualization](skills/paper-visualization/SKILL.md) | 논문 Figure 및 실험 결과 시각화 |
| [meeting-presentation](skills/meeting-presentation/SKILL.md) | 미팅용 슬라이드 작성·리디자인에만 사용. 회의록, 보고서, 단순 검토는 제외 |
| [writing-style](skills/writing-style/SKILL.md) | 두괄식 실험 문서 작성 |
| [goal-md](skills/goal-md/SKILL.md) | 연구 목적과 입출력 시스템 정의 및 구현 검증 기준 작성 |
| [project-management](skills/project-management/SKILL.md) | 연구 프로젝트 구조화 및 Git 기반 실험 버전 관리 |
| [interview-me](https://github.com/addyosmani/agent-skills/tree/main/skills/interview-me) | 인터뷰 기반 요구사항 구체화 |

설치 또는 업데이트 후 새 세션에서 `/skills`로 여덟 스킬이 인식되는지 확인합니다.
