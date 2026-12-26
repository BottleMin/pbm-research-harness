---
name: pbm-research-doctor
description: “설정이 최신인지 확인해줘”, “Codex 설정이 최신이야?”, “Claude 설정이 최신이야?”, “pbm-research 업데이트가 끝났어?” 등 공용 전역 지침과 pbm-research 플러그인의 설치·동기화 상태를 읽기 전용으로 진단한다. 업데이트 요청은 pbm-research-update가 처리한다.
---

# PBM Research 진단

설치, 설정 변경, 복구는 하지 않는다. 업데이트 직후에는 같은 사본과 SHA를 재사용한다. 단독 실행 시 기존 인증으로 https://github.com/BottleMin/pbm-research-harness 의 최신 main을 별도 폴더에 받아 SHA를 확인한다. 기준을 확인할 수 없으면 최신 여부를 단정하지 않는다. claude.ai 채팅처럼 사용자의 설정에 접근할 수 없는 곳에서는 확인 불가로 답하고 Codex나 Claude Code에서 요청하도록 안내한다.

요청한 항목만 검사한다. 기본 대상은 전역 지침과 CLI 플러그인이다.

- **로컬, 서버, 컨테이너** — 저장소 루트에서 `bash setup.sh --check`로 설치된 Codex와 Claude의 두 항목을 확인한다. Codex만 검사하면 `bash install.sh --doctor`, 플러그인만 검사하면 `bash install.sh --check`, 지침만 검사하면 `AGENTS.md`와 `${CODEX_HOME:-$HOME/.codex}/AGENTS.md`를 비교한다.
- **Codex GitHub 직접 연결** — 위의 읽기 전용 검사를 그대로 사용한다. `marketplaceSource.sourceType`이 `git`이면 Codex가 관리하는 사본을 검사한다. 이 저장소의 버전이 오래됐다면 `codex plugin marketplace upgrade pbm-research-codex`를 안내한다. 진단 중에는 갱신, 재등록, 로컬 설치를 하지 않는다.
- **Codex Cloud** — 전역 지침은 Codex Personalization의 `get_custom_instructions`로 읽어 같은 커밋의 AGENTS.md와 비교한다. 도구가 없으면 확인 불가로 표시하고 **Settings → Personalization → Custom instructions → Codex**를 안내한다. 로컬 파일로 대체하지 않는다. CLI 플러그인은 `bash install.sh --check`로 별도 확인한다.
- **Claude 계정 플러그인** — `managed elsewhere`로 표시된 항목은 계정이나 GitHub에서 받은 플러그인이며 이 기기에 내려온 버전을 뜻한다. `MISSING`이면 설치하고 `DISABLED`이면 켜야 한다고 안내한다. `OUTDATED`이면 `pbm-research-update` 스킬로 업데이트할 수 있다고 안내한다.
- **ChatGPT 계정 플러그인** — 요청받은 경우 계정의 설치 정보로만 판정한다. CLI 검증 결과로 계정 동기화를 추정하지 않는다.

기준 SHA와 항목별 결과를 간결하게 보고한다. 불일치와 확인 불가를 구분하고 원인과 다음 조치를 알린다. 요청한 모든 항목의 일치를 확인했을 때만 업데이트 완료로 보고한다.
