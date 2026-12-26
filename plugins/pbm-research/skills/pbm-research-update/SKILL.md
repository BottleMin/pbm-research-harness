---
name: pbm-research-update
description: “하네스 업데이트해줘”, “설정 업데이트해줘”, “pbm-research 업데이트해줘” 등 Codex나 Claude의 PBM 플러그인과 전역 프롬프트를 갱신하는 요청에 사용한다. 상태 확인, 사용법 질문, 앱 업그레이드와 개인 설정 변경은 제외한다.
---

# PBM Research 업데이트

기본 범위는 이 기기에 설치된 Codex와 Claude의 **플러그인과 전역 지침 모두**다. 사용자가 지정한 대상과 범위를 지킨다. 확인만 요청하면 변경 없이 `pbm-research-doctor`로 점검한다. 기기에 접근할 수 없으면 Codex나 Claude Code에서 요청하도록 안내한다.

기존 인증으로 https://github.com/BottleMin/pbm-research-harness 의 최신 main을 별도 폴더에 받고 SHA를 확인한다. 접근 실패 시 중단한다. 사용자 프로젝트에서 pull하지 않는다. 같은 커밋의 README.md와 AGENTS.md를 기준으로 삼는다.

## 로컬, 서버, 컨테이너

저장소 루트에서 `bash setup.sh`를 실행한다. 한 도구만 지정하면 `--agent codex` 또는 `--agent claude`를 붙인다. 플러그인만 요청하면 `--plugin-only`, 전역 프롬프트만 요청하면 `--instructions-only`를 추가한다.

Codex GitHub 연결은 스크립트가 기존 마켓플레이스를 갱신하고 검증한 뒤 전역 지침을 백업·적용한다. 실패하면 로컬 설치로 전환하거나 지침을 따로 덮어쓰지 않는다. Claude가 `OUTDATED`이면 아래 설치 방식에 맞춰 처리한다.

## Codex Cloud

CLI 플러그인은 `bash setup.sh --agent codex --plugin-only`로 갱신한다. 계정 전역 지침은 변경이 있을 때만 Codex Personalization에서 백업 후 적용한다. 도구가 없으면 **Settings → Personalization → Custom instructions → Codex**와 AGENTS.md 본문을 안내한다. 로컬 파일로 대체하지 않는다.

## Claude 계정 플러그인

설치 방식에 맞는 방법 하나만 쓴다. 방식을 확인할 수 없으면 사용자에게 묻는다. 다른 방식으로 새로 설치하면 같은 스킬이 두 벌 생긴다.

- **계정에 파일로 업로드한 경우** — 계정에 플러그인을 저장하는 도구가 있으면 받은 사본의 `plugins/pbm-research`로 교체한다. 전송 전에 사용자의 확인을 받는다. 도구가 없으면 Claude Code에서 “계정의 pbm-research 플러그인을 업데이트해줘”라고 요청하도록 안내한다.
- **계정에 GitHub 저장소로 연결한 경우** — https://claude.ai/customize/plugins 의 해당 마켓플레이스에서 **Check for updates**를 누르도록 안내한다.
- **이 기기에서 GitHub 마켓플레이스로 설치한 경우** — `claude plugin marketplace update <마켓플레이스>`와 `claude plugin update pbm-research@<마켓플레이스>`를 실행한다.

## 마무리

개별 스킬을 복사하거나 업데이트를 재호출하지 않는다. `interview-me`, 다른 스킬, 인증 정보와 원격 저장소는 그대로 둔다. 충돌을 강제로 우회하지 말고 독립적인 작업은 계속한다.

마지막에 받은 사본의 `plugins/pbm-research/skills/pbm-research-doctor/SKILL.md`를 읽고 같은 SHA와 요청 범위로 점검한다. 백업 경로와 미해결 항목을 함께 보고하고 변경 시 새 세션에서 확인하도록 안내한다.
