---
name: pbm-research-doctor
description: Codex의 PBM 플러그인과 전역 지침이 최신인지, 설치와 동기화가 정상인지 확인한다. 상태 확인은 읽기 전용이다.
---

# PBM Research 진단

설치·갱신·복구하지 않는다. 업데이트 직후에는 검증한 사본과 SHA를 재사용한다. 단독 실행은 기존 인증으로 https://github.com/BottleMin/pbm-research-harness 의 최신 main을 별도 폴더에 받아 SHA를 확인한다. 원격 확인이 불가능하면 로컬 일치와 최신 여부를 구분한다.

- 로컬·서버·컨테이너에서는 사본 루트에서 `bash install.sh --doctor`로 전역 지침과 플러그인을 각각 검사한다. GitHub 직접 연결도 같다. 한 항목만 요청하면 `bash setup.sh --check`에 `--plugin-only` 또는 `--instructions-only`를 붙인다.
- Codex Cloud에서는 CLI 플러그인을 `bash install.sh --check`로 검사한다. 전역 지침은 Codex Personalization의 `get_custom_instructions`로 읽어 같은 SHA의 AGENTS.md와 비교한다. 접근할 수 없다면 확인 불가로 표시하고 Settings → Personalization → Custom instructions → Codex를 안내한다.
- ChatGPT 계정 플러그인은 요청받은 경우에만 계정의 설치 정보로 직접 확인한다. 로컬 상태로 계정 동기화를 추정하지 않는다.

기준 SHA, 요청한 항목별 일치 여부, 원인과 필요한 조치만 보고한다. 불일치하면 `pbm-research-update`를 안내한다.
