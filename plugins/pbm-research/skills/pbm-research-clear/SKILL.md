---
name: pbm-research-clear
description: Explicit removal only. Back up and remove the PBM Research plugin and its global instructions without reinstalling. PBM 초기화 요청에만 사용한다.
---

# PBM Research 초기화

사용자가 PBM 초기화를 실행하라고 명시한 경우에만 진행한다. 기능 설명이나 진단 요청에는 변경하지 않는다. 재설치하거나 업데이트를 호출하지 않는다.

설치 경로 밖에 있는 BottleMin/pbm-research-harness의 신뢰할 수 있는 사본을 사용한다. 없으면 기존 인증으로 https://github.com/BottleMin/pbm-research-harness 의 main을 별도 폴더에 받는다. 초기화 옵션이 없으면 중단한다. 인자 없이 설치 스크립트를 실행하지 않는다.

- **로컬 Codex** — 저장소 루트에서 `bash install.sh --clear`를 실행한다. PBM 전용 마켓플레이스, 플러그인, 식별된 전역 지침을 백업 후 제거한다.
- **Codex Cloud** — CLI 설치본은 `bash install.sh --clear-plugin`으로만 제거한다. 계정 전역 지침은 Codex Personalization의 `get_custom_instructions`로 읽고, 기존 값을 비공개 경로에 백업한 뒤 저장소 AGENTS.md와 일치하는 부분만 `update_custom_instructions`로 제거하고 다시 읽어 확인한다. 도구가 없으면 **Settings → Personalization → Custom instructions → Codex**를 안내하고 로컬 파일로 대체하지 않는다.
- **계정 플러그인** — 별도 설치가 있다면 CLI 제거와 구분한다. 백업 및 제거 권한을 확인할 수 없으면 Plugins → Installed에서 백업 후 제거하는 방법을 안내한다.

개인 지침과 구분할 수 없는 내용, 다른 플러그인, `interview-me`, 인증 정보, 연구 파일, 기존 백업은 보존한다. 제거한 대상, 백업 경로와 미확인·미처리 항목을 구분해 보고한다. 새 세션에서 확인하도록 안내한다.
