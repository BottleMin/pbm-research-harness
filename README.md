# byungmin-codex

Mac, Linux SSH 서버, Dev Container에서 공통으로 사용하는 Codex 전역 프롬프트와 스킬 모음입니다.

## 설정

Codex에서 다음 요청을 입력합니다.

```text
https://github.com/BottleMin/byungmin-codex 를 참고해서 현재 환경에 Codex를 설정해 줘.

1. 저장소의 AGENTS.md를 ${CODEX_HOME:-$HOME/.codex}/AGENTS.md에 전역 프롬프트로 설정해 줘. 기존 파일이 있으면 백업해 줘.
2. $skill-installer를 사용해서 BottleMin/byungmin-codex 저장소의 다음 스킬을 설치해 줘.
   - skills/paper-writing
   - skills/paper-visualization
   - skills/writing-style
   - skills/goal-md
3. $skill-installer를 사용해서 addyosmani/agent-skills 저장소의 skills/interview-me도 함께 설치해 줘.

이미 설치된 스킬은 확인하고, 설치 결과와 실패한 항목을 보고해 줘.
```

## 스킬

| 스킬 | 용도 |
| --- | --- |
| [paper-writing](skills/paper-writing/SKILL.md) | 논문 작성 및 교정 |
| [paper-visualization](skills/paper-visualization/SKILL.md) | 논문 Figure 및 실험 결과 시각화 |
| [writing-style](skills/writing-style/SKILL.md) | 두괄식 실험 문서 작성 |
| [goal-md](skills/goal-md/SKILL.md) | 연구 목적과 입출력 시스템 정의 및 구현 검증 기준 작성 |
| [interview-me](https://github.com/addyosmani/agent-skills/tree/main/skills/interview-me) | 인터뷰 기반 요구사항 구체화 |

설치 후 새 세션에서 `/skills`로 다섯 스킬이 인식되는지 확인합니다.
