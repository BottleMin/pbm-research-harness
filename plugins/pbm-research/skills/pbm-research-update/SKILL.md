---
name: pbm-research-update
description: 요청한 PBM 플러그인과 전역 지침을 갱신한다. 상태 확인·사용법 질문·앱 업그레이드는 제외한다.
---

점검만 요청하면 `pbm-research-doctor`를 쓴다. 갱신은 기존 인증으로 https://github.com/BottleMin/pbm-research-harness 의 main을 별도 폴더에 받아 SHA를 확인한다. 접근 실패나 충돌 시 중단한다.

- 로컬·서버·컨테이너 — GitHub 직접 연결도 사본 루트에서 `bash setup.sh`로 두 항목을 갱신한다. 한 항목만 요청하면 `--plugin-only` 또는 `--instructions-only`를 붙인다.
- Codex Cloud — CLI는 `bash setup.sh --plugin-only`. 계정 지침은 변경이 있을 때만 Personalization에서 백업 후 적용한다. 접근 불가 시 Settings → Personalization → Custom instructions → Codex와 AGENTS.md 본문을 안내한다.

설치 방식을 바꾸거나 파일을 따로 덮어쓰지 않는다. 재호출하지 않는다. 같은 사본의 `plugins/pbm-research/skills/pbm-research-doctor/SKILL.md`로 요청 범위를 검증한다. 모두 일치해야 완료로 보고한다. 변경 내용, 백업 경로, 미확인 항목과 새 세션 필요 여부를 알린다.
