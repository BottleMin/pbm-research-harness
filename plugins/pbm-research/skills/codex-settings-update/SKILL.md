---
name: codex-settings-update
description: Use for “Codex 설정 업데이트해줘”, “코덱스 설정 동기화”, or updating this device’s Codex instructions and skills from BottleMin/pbm-research-codex. Exclude Codex app upgrades, project dependencies, and questions about how to update.
---

# Codex 설정 업데이트

1. 기존 인증으로 https://github.com/BottleMin/pbm-research-codex 의 최신 main을 별도 작업 폴더에 받고 SHA를 확인한다. 사용자 프로젝트에서는 pull하지 않는다. 접근 실패 시 중단한다.
2. 같은 커밋의 README.md를 확인한다. 확인 요청이면 전역 지침을 비교하고 저장소 루트에서 `bash install.sh --check`만 실행한다. 업데이트 요청이면 다음 절차를 적용한다.
3. AGENTS.md와 현재 전역 지침을 비교한다. 로컬은 README의 백업·검증 절차를 따른다. Codex Cloud는 Codex Personalization의 get_custom_instructions와 update_custom_instructions를 쓴다. 도구가 없으면 Settings → Personalization → Custom instructions → Codex를 안내하고 로컬 파일로 대체하지 않는다. 플러그인 업데이트는 계속한다.
4. 저장소 루트에서 `bash install.sh`를 실행하고 `bash install.sh --check`로 검증한다. 이 스킬도 플러그인에 포함된다. 개별 스킬을 복사하거나 재호출하지 않는다. 충돌은 보고하고 강제로 우회하지 않는다. `interview-me`, 다른 스킬, 인증 정보와 원격 저장소는 그대로 둔다. 설정 변경은 설치 스크립트의 Codex CLI 등록에 한정한다.
5. SHA, 적용 결과, 백업 경로 및 미해결 항목을 보고한다. 변경 시 새 세션에서 반영된다고 안내한다.
