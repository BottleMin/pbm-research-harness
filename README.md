# byungmin-codex

Mac, Linux SSH 서버, Dev Container에서 공통으로 사용하는 Codex 전역 프롬프트와 스킬 모음입니다.

## 설치 및 업데이트

최초 설치와 업데이트 모두 Codex에 아래 요청을 입력합니다.

```text
https://github.com/BottleMin/byungmin-codex 를 참고해서 현재 환경에 Codex를 설정해 줘.

1. 저장소의 AGENTS.md를 ${CODEX_HOME:-$HOME/.codex}/AGENTS.md에 전역 프롬프트로 설정해 줘. 기존 파일이 있으면 백업해 줘.
2. $skill-installer를 사용해 아래 스킬을 각 저장소의 최신 버전으로 설치하거나 업데이트해 줘.
   - BottleMin/byungmin-codex: skills/paper-writing, skills/paper-visualization, skills/writing-style, skills/goal-md
   - addyosmani/agent-skills: skills/interview-me

${CODEX_HOME:-$HOME/.codex}/skills와 ~/.agents/skills에서 기존 설치본을 확인해 줘.
없으면 새로 설치하고, 있으면 임시 경로에 최신 버전을 받아 스킬 폴더 전체를 비교해 줘.
같으면 유지하고, 다르면 기존 폴더를 스킬 경로 밖에 백업한 뒤 원래 위치에서 교체·검증해 줘.
검증에 실패하면 백업을 복원해 줘. 중복 설치나 심볼릭 링크는 변경하지 말고 알려 줘.
스킬별로 신규 설치, 업데이트, 최신 유지, 보류 또는 실패 여부와 백업 경로를 알려 줘.
```

## 스킬

| 스킬 | 용도 |
| --- | --- |
| [paper-writing](skills/paper-writing/SKILL.md) | 논문 작성 및 교정 |
| [paper-visualization](skills/paper-visualization/SKILL.md) | 논문 Figure 및 실험 결과 시각화 |
| [writing-style](skills/writing-style/SKILL.md) | 두괄식 실험 문서 작성 |
| [goal-md](skills/goal-md/SKILL.md) | 연구 목적과 입출력 시스템 정의 및 구현 검증 기준 작성 |
| [interview-me](https://github.com/addyosmani/agent-skills/tree/main/skills/interview-me) | 인터뷰 기반 요구사항 구체화 |

설치 또는 업데이트 후 새 세션에서 `/skills`로 다섯 스킬이 인식되는지 확인합니다.
