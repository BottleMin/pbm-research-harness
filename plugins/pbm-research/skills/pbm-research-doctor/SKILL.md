---
name: pbm-research-doctor
description: PBM 플러그인과 전역 지침의 설치·동기화 상태를 변경 없이 확인한다.
---

설치·수정하지 않는다. 갱신 직후에는 같은 사본과 SHA를 쓴다. 단독 진단은 기존 인증으로 https://github.com/BottleMin/pbm-research-harness 의 main을 별도 폴더에 받아 SHA를 확인한다. 원격 확인 실패 시 최신 여부는 미확인이다.

- 로컬·서버·컨테이너 — `bash install.sh --doctor`. 한 항목만 요청하면 `bash setup.sh --check`에 `--plugin-only` 또는 `--instructions-only`를 붙인다.
- Codex Cloud — CLI는 `bash install.sh --check`, 전역 지침은 Personalization의 `get_custom_instructions`와 같은 SHA의 AGENTS.md를 대조한다. 접근 불가 시 Settings → Personalization → Custom instructions → Codex를 안내한다.
- 계정 플러그인은 요청 시 별도 확인한다. CLI로 추정하지 않는다.

기준 SHA, 요청 항목별 일치 여부, 원인과 필요한 조치만 보고한다.
