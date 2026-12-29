---
name: pbm-research-update
description: Codex에서 PBM 하네스, 플러그인 또는 전역 지침을 갱신할 때 사용한다. 상태 확인, 사용법 질문, 앱 업그레이드는 제외한다.
---

# PBM Research 업데이트

기본 범위는 이 기기의 Codex 플러그인과 전역 지침이다. 지정한 범위만 변경한다. 확인만 요청하면 `pbm-research-doctor`로 진단한다.

기존 인증으로 https://github.com/BottleMin/pbm-research-harness 의 최신 main을 별도 폴더에 받아 SHA를 확인한다. 접근 실패 시 중단한다. 사용자 프로젝트에서 pull하지 않는다.

- 로컬·서버·컨테이너에서는 사본 루트에서 `bash setup.sh`를 실행한다. 플러그인만 요청하면 `--plugin-only`, 전역 지침만 요청하면 `--instructions-only`를 붙인다. GitHub 직접 연결은 같은 명령을 쓴다. 검증 실패 시 로컬 설치로 바꾸거나 전역 지침을 따로 덮어쓰지 않는다.
- Codex Cloud에서는 CLI 플러그인에 `bash setup.sh --plugin-only`를 쓴다. 계정 전역 지침은 변경이 있을 때만 Codex Personalization에서 백업 후 적용한다. 도구가 없으면 Settings → Personalization → Custom instructions → Codex와 AGENTS.md 본문을 안내한다. 로컬 파일로 대체하지 않는다.

스킬을 개별 복사하거나 업데이트를 재호출하지 않는다. 충돌을 우회하지 않는다. 다른 설정·인증 정보·원격 저장소는 유지한다.

같은 사본의 `plugins/pbm-research/skills/pbm-research-doctor/SKILL.md`를 읽고 같은 SHA와 요청 범위로 검증한다. 모두 일치해야 완료로 보고한다. 변경 내역, 백업 경로, 확인하지 못한 항목과 새 세션 필요 여부를 알린다.
