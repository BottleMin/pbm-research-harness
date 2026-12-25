# pbm-research-codex

연구용 스킬 7개를 Codex 플러그인 `pbm-research` 하나로 관리합니다. [interview-me](https://github.com/addyosmani/agent-skills/tree/main/skills/interview-me)는 별도 스킬입니다. 이 저장소에서는 설치하거나 업데이트하지 않습니다.

## 최초 설치 또는 기존 기기 전환

비공개 저장소에 접근할 수 있는 GitHub 계정, Python 3.9 이상, `codex plugin`을 지원하는 Codex CLI가 필요합니다. 기기별로 한 번 요청하세요.

```text
https://github.com/BottleMin/pbm-research-codex 의 최신 main에서 README에 따라 bash install.sh로 pbm-research 플러그인을 설치하고 전역 지침도 업데이트해줘.
```

기존 개별 스킬을 사용하는 기기도 같은 절차로 전환합니다. 이전 업데이트 스킬이 개별 복사를 안내해도 최신 main의 설치 스크립트만 사용하세요.

## 이후 업데이트

새 세션에서 **“Codex 설정 업데이트해줘”**라고 요청하세요. 직접 호출하려면 `$pbm-research:codex-settings-update`를 사용합니다. [업데이트 절차](plugins/pbm-research/skills/codex-settings-update/SKILL.md)는 현재 기기에서 최신 main을 확인합니다. 다른 기기에서도 업데이트 요청을 한 번씩 실행합니다.

### 플러그인만 설치하거나 확인하기

최신 main 사본의 루트에서 실행합니다.

```bash
bash install.sh
bash install.sh --check
```

- 스크립트는 `${CODEX_HOME:-$HOME/.codex}/pbm-research-source`에 마켓플레이스 원본을 보관하고 Codex CLI로 `pbm-research@pbm-research-codex`를 등록합니다. 설치에 사용한 Git 사본을 옮겨도 됩니다.
- 플러그인 검증 후 `~/.agents/skills`와 `${CODEX_HOME:-$HOME/.codex}/skills`에서 아래 7개 이름의 기존 설치본을 각각 검색 경로 밖의 `pbm-backup-*` 폴더로 옮깁니다. 양쪽에 있으면 둘 다 보존합니다. 출력된 경로에서 로컬 변경을 확인하세요.
- 같은 버전이어도 파일이 바뀌면 갱신합니다. Python 캐시는 비교에서 제외합니다. 대상 내부의 끊어진 링크와 캐시 안의 링크를 포함한 심볼릭 링크, 다른 경로의 동명 마켓플레이스 등 충돌이 있으면 중단합니다.
- `--check`는 설치 없이 검사하고 불일치 시 종료 코드 1을 반환합니다. 단일 플러그인으로 관리하므로 이전 `--project-only` 옵션은 제거했습니다.

### 전역 지침 업데이트

[AGENTS.md](AGENTS.md)는 플러그인과 별도로 적용합니다. 로컬 Codex에서는 `${CODEX_HOME:-$HOME/.codex}/AGENTS.md`와 비교합니다. 링크는 보류하고 변경본은 고유한 경로에 백업한 뒤 교체합니다. 적용 후 원본과 비교하고 검증 실패 시 복원합니다. Codex Cloud에서는 Codex Personalization을 사용합니다. 도구가 없으면 Settings → Personalization → Custom instructions → Codex에서 적용합니다.

## 스킬과 자동 호출

새 세션의 `/skills`에서 아래 7개를 확인합니다. 기존 `$interview-me`는 독립적으로 유지됩니다. `project-management`는 직접 호출한 작업에서만 적용합니다. 나머지 6개는 요청에 따라 자동 선택될 수 있습니다.

| 직접 호출 | 용도 |
| --- | --- |
| [`$pbm-research:codex-settings-update`](plugins/pbm-research/skills/codex-settings-update/SKILL.md) | 현재 기기의 전역 지침과 플러그인 업데이트 |
| [`$pbm-research:paper-writing`](plugins/pbm-research/skills/paper-writing/SKILL.md) | 논문 작성 및 교정 |
| [`$pbm-research:paper-visualization`](plugins/pbm-research/skills/paper-visualization/SKILL.md) | 논문 Figure 및 실험 결과 시각화 |
| [`$pbm-research:meeting-presentation`](plugins/pbm-research/skills/meeting-presentation/SKILL.md) | 미팅용 슬라이드 작성·리디자인만 해당. 회의록, 보고서, 단순 검토 제외 |
| [`$pbm-research:writing-style`](plugins/pbm-research/skills/writing-style/SKILL.md) | 두괄식 실험 문서 작성 |
| [`$pbm-research:goal-md`](plugins/pbm-research/skills/goal-md/SKILL.md) | 연구 목표, 시스템 입출력과 구현 검증 기준 작성 |
| [`$pbm-research:project-management`](plugins/pbm-research/skills/project-management/SKILL.md) | 직접 호출 시 연구 프로젝트 구조화 및 Git 기반 실험 버전 관리 |
