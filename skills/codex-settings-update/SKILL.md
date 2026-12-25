---
name: codex-settings-update
description: Use for “Codex 설정 업데이트해줘”, “코덱스 설정 동기화”, or updating this device’s Codex instructions and skills from BottleMin/pbm-research-codex. Exclude Codex app upgrades, project dependencies, and questions about how to update.
---

# Codex 설정 업데이트

현재 기기만 대상으로 한다. 사용자가 업데이트를 요청하면 다음 절차를 수행한다. 확인만 요청하면 비교 결과만 보고한다.

1. 기존 GitHub 인증을 이용해 https://github.com/BottleMin/pbm-research-codex 의 최신 main을 별도 작업 폴더에 받아 커밋 SHA를 확인한다. 현재 연구 저장소에서 pull하지 않는다. 접근할 수 없으면 원인을 알리고 중단한다.
2. 같은 커밋의 README.md에서 설치 대상을 확인한다. 이 스킬을 다시 호출하지 않는다. 전역 지침은 매번 AGENTS.md 원문과 비교한다. Codex Cloud에서는 Codex Personalization의 get_custom_instructions와 update_custom_instructions를 사용한다. 도구가 없으면 로컬 파일로 대체하지 말고 Settings → Personalization → Custom instructions → Codex를 안내하고 스킬 설치를 계속한다. 파일 기반 로컬 Codex는 README의 전역 지침 설치 절차를 따른다.
3. 저장소 skills/의 각 스킬(이 스킬 포함)과 addyosmani/agent-skills의 최신 main에 있는 skills/interview-me를 확인한다. 외부 스킬은 해당 폴더만 가져온다. 설치된 스킬은 `${CODEX_HOME:-$HOME/.codex}/skills`와 `~/.agents/skills`에서 같은 이름으로만 찾는다. 다른 이름의 스킬을 이동하거나 삭제하지 않는다.
4. 중복 설치, 루트나 하위 경로에 심볼릭 링크가 있는 스킬은 보류한다. 캐시 안의 링크와 끊어진 링크도 먼저 확인한다. 그 후 원본과 설치본을 비교할 때는 `__pycache__`, `*.pyc`, `*.pyo`를 제외한다. 동일하면 유지하고, 신규는 ~/.agents/skills에 설치한다. 변경된 항목은 스킬 검색 경로 밖에 고유한 백업을 만든 뒤 기존 위치에서 교체한다. 교체 후 원본과 비교하고 검증 실패 시 복원한다. 업데이트 스킬 자체는 마지막에 처리한다.
5. 적용한 SHA, 항목별 결과와 백업 위치를 보고한다. 새 세션에서 /skills로 확인하도록 안내한다. 사용자 프로젝트, 인증 정보, config.toml, 원격 저장소는 변경하지 않는다.
