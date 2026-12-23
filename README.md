# pbm-research-codex

Mac, Linux SSH 서버, Dev Container에서 공통으로 사용하는 Codex 전역 프롬프트와 스킬 모음입니다.

## 설치 및 업데이트

최초 설치와 업데이트 모두 Codex에 아래 요청을 입력합니다. 실행할 때마다 Codex가 [AGENTS.md](AGENTS.md)와 스킬 6개의 최신 버전을 확인하고 변경된 항목만 자동으로 업데이트합니다.

```text
https://github.com/BottleMin/pbm-research-codex 를 참고해서 현재 환경에 Codex를 설정해 줘.

1. 스킬을 업데이트할 때마다 전역 프롬프트도 함께 동기화해 줘. 스킬에 변경이 없어도 이 단계를 실행해 줘.
   - GitHub의 BottleMin/pbm-research-codex 최신 main 브랜치에서 AGENTS.md를 받아 줘.
   - 대상은 ${CODEX_HOME:-$HOME/.codex}/AGENTS.md야. 대상이 심볼릭 링크이면 변경하지 말고 보류해 줘.
   - 파일이 없으면 새로 설치하고, 내용이 같으면 백업 없이 유지해 줘.
   - 내용이 다르면 기존 파일을 고유한 백업 경로에 복사한 뒤 최신본으로 교체해 줘.
   - 설치 또는 교체 후 원본과 내용이 일치하는지 검증하고, 검증에 실패하면 이전 상태로 복원해 줘.

2. 최신 main을 임시 경로에 받아 저장소 루트에서 bash install.sh --project-only를 실행해 줘.
   - project-management 설치와 검증은 이 명령으로 처리해 줘. 실패하면 기존 설치를 보존하고 오류를 알려 줘.
   - research-project가 있으면 새 버전 검증 후 기존 폴더 또는 링크 자체를 스킬 검색 경로 밖에 백업하고 경로를 알려 줘.

3. $skill-installer를 사용해 아래 스킬을 각 저장소의 최신 버전으로 설치하거나 업데이트해 줘.
   - BottleMin/pbm-research-codex: skills/paper-writing, skills/paper-visualization, skills/writing-style, skills/goal-md
   - addyosmani/agent-skills: skills/interview-me

${CODEX_HOME:-$HOME/.codex}/skills와 ~/.agents/skills에서 기존 설치본을 확인해 줘.
없으면 새로 설치하고, 있으면 임시 경로에 최신 버전을 받아 스킬 폴더 전체를 비교해 줘.
같으면 유지하고, 다르면 기존 폴더를 스킬 경로 밖에 백업한 뒤 원래 위치에서 교체·검증해 줘.
검증에 실패하면 백업을 복원해 줘. 중복 설치나 심볼릭 링크는 변경하지 말고 알려 줘.
전역 AGENTS.md와 각 스킬에 대해 신규 설치, 업데이트, 최신 유지, 보류 또는 실패 여부와 백업 경로를 알려 줘.
```

## 이전 이름에서 업데이트

최신 저장소에서 `bash install.sh`를 실행하면 `research-project`가 `project-management`로 전환됩니다. 이 스킬만 업데이트하려면 `bash install.sh --project-only`를 실행하세요. `bash install.sh --check`는 파일을 변경하지 않고 전환이 필요한지 확인합니다. 기존 폴더는 백업되며 로컬 수정은 새 버전에 자동 병합되지 않습니다. 새 세션에서 `$project-management`로 호출하세요.

## 자동 호출

저장소의 다섯 스킬은 모두 `agents/openai.yaml`에 `allow_implicit_invocation: true`를 설정합니다. 별도로 설치하는 `interview-me`는 Codex의 기본 자동 호출 설정을 사용합니다. 설치 후 새 세션에서 요청에 맞는 스킬을 Codex가 선택합니다. 특정 스킬을 지정하려면 `$project-management`처럼 이름을 입력하세요. 자동 호출만으로 커밋이나 푸시가 승인되지는 않습니다.

## 스킬

| 스킬 | 용도 |
| --- | --- |
| [paper-writing](skills/paper-writing/SKILL.md) | 논문 작성 및 교정 |
| [paper-visualization](skills/paper-visualization/SKILL.md) | 논문 Figure 및 실험 결과 시각화 |
| [writing-style](skills/writing-style/SKILL.md) | 두괄식 실험 문서 작성 |
| [goal-md](skills/goal-md/SKILL.md) | 연구 목적과 입출력 시스템 정의 및 구현 검증 기준 작성 |
| [project-management](skills/project-management/SKILL.md) | 연구 프로젝트 구조화 및 Git 기반 실험 버전 관리 |
| [interview-me](https://github.com/addyosmani/agent-skills/tree/main/skills/interview-me) | 인터뷰 기반 요구사항 구체화 |

설치 또는 업데이트 후 새 세션에서 `/skills`로 여섯 스킬이 인식되는지 확인합니다.
