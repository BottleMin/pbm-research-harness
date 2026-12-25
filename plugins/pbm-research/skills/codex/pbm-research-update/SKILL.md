---
name: pbm-research-update
description: “Codex 설정 업데이트해줘”, “코덱스 설정 동기화”, “pbm-research 업데이트해줘” 등 전역 지침이나 플러그인 변경 요청에 사용한다. 상태 확인만 하는 요청, 사용법 질문, 앱 업그레이드는 제외한다.
---

# PBM Research 업데이트

기본적으로 **Codex 전역 지침과 pbm-research 플러그인**을 함께 업데이트한다. 사용자가 범위를 지정하면 그 범위만 처리한다. 확인만 요청하면 변경 없이 `$pbm-research:pbm-research-doctor`로 점검한다.

기존 인증으로 https://github.com/BottleMin/pbm-research-harness 의 최신 main을 별도 작업 폴더에 받고 SHA를 확인한다. 접근 실패 시 중단한다. 사용자 프로젝트에서 pull하지 않는다. 같은 커밋의 README.md와 AGENTS.md를 기준으로 삼는다.

- **로컬, 서버, 컨테이너** — 저장소 루트에서 `bash setup.sh`를 실행한다. 설치된 Codex와 Claude를 찾아 전역 지침과 플러그인을 백업 후 함께 적용한다. 하나만 요청받으면 플러그인은 `bash install.sh`, 지침은 README의 직접 적용 절차를 따른다.
- **Codex Cloud 전역 지침** — 변경이 있을 때만 적용한다. Codex Personalization의 `get_custom_instructions`와 `update_custom_instructions`를 사용한다. 로컬 파일로 대체하지 않는다. 자동 적용이 불가능하면 **Settings → Personalization → Custom instructions → Codex** 경로와 복사할 AGENTS.md 본문을 제공한다.
- **Codex Cloud CLI 플러그인** — 저장소 루트에서 `bash install.sh`를 실행한다.

개별 스킬을 복사하거나 업데이트를 재호출하지 않는다. `interview-me`, 다른 스킬, 인증 정보와 원격 저장소는 그대로 둔다.

충돌을 강제로 우회하지 말고 독립적인 작업은 계속한다. 마지막에 받은 사본의 `plugins/pbm-research/skills/codex/pbm-research-doctor/SKILL.md`를 읽고 같은 SHA와 요청 범위로 점검한다. 백업 경로와 미해결 항목을 함께 보고하고 변경 시 새 세션에서 확인하도록 안내한다.
