---
name: pbm-research-doctor
description: PBM 플러그인과 전역 지침을 진단하고 명시적으로 갱신을 요청한 경우에만 업데이트한다.
---

기본은 읽기 전용이다. 상태 확인, 사용법 질문, 갱신 후 검증에서는 설치를 변경하지 않는다. 초기화·제거는 수행하지 않는다.

기존 인증으로 https://github.com/BottleMin/pbm-research-harness 의 main을 별도 폴더에 받아 SHA를 확인한다. 후속 검증은 같은 사본을 쓴다. 접근 실패 시 최신 여부를 미확인으로 남기고 갱신하지 않는다.

- 진단 — 사본 루트에서 `bash install.sh --doctor`. 한 항목만 요청하면 `bash setup.sh --check`에 `--plugin-only` 또는 `--instructions-only`를 붙인다.
- 명시적 갱신 — 로컬·서버·컨테이너와 GitHub 연결 모두 `bash setup.sh`를 쓴다. 기본은 두 항목이며 범위를 지정하면 같은 옵션을 붙인다. 충돌이나 실패 시 설치 방식을 바꾸거나 파일을 따로 덮어쓰지 않는다. 같은 범위를 다시 진단한다.
- Codex Cloud — CLI 진단은 `bash install.sh --check`, 갱신은 `bash setup.sh --plugin-only` 후 재진단한다. 계정 지침은 Personalization의 `get_custom_instructions`로 대조하고 갱신 요청과 차이가 있을 때만 백업 후 적용하고 다시 읽는다. 접근 불가 시 Settings → Personalization → Custom instructions → Codex와 AGENTS.md를 안내한다. 계정 플러그인은 요청 시 별도로 확인한다.

기준 SHA, 요청 범위별 일치 여부와 미확인 항목을 알린다. 갱신 시 변경 내용, 백업 경로, 새 세션 필요 여부를 덧붙인다. 검증에 성공해야 완료로 보고한다.
