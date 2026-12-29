---
name: meeting-presentation
description: 직접 호출 시 연구 미팅용 슬라이드를 만들거나 다듬는다. 분석만 요청하면 만들지 않는다.
---

- 요청 형식에 맞는 기존 발표 도구를 쓴다. 자료와 관련 연구 기록에서 결정할 질문, 검증 조건, 결과와 한계, 다음 결정을 연결한다. 예시는 배치와 문체만 참고한다.
- 원본은 보존하고 사본에서 수정한다. 수치·해석·출처와 편집 가능성을 유지한다. 불일치는 알린다. 발표자 노트는 결과물에서 뺀다.
- 기본은 흰색 16:9, 검정 글자, 왼쪽 위 굵은 제목 24pt, 본문 16pt다. 표본·단위·조건·출처와 판단을 바꿀 한계는 근거 곁에 둔다. 예시와 실측을 구분한다.
- 필요할 때만 [흐름](references/storytelling.md), [구성과 문체](references/slide-patterns.md), [서식](references/layout-spec.md)을 본다. 로컬 PPTX에는 [마스터](assets/template.pptx)와 [제작 도구](scripts/deck_kit.py)를 쓸 수 있다.
- 전 장을 렌더링한다. 원자료와 수치·단위를 대조하고 겹침·잘림·가독성을 확인한다. PPTX는 [전체 검사](scripts/check_deck.py)와 [글 상자 진단](scripts/textbox.py)을 활용한다. 수정 후 재검사하고 남은 제약과 글꼴 대체를 밝힌다.
