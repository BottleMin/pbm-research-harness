---
name: meeting-presentation
description: 직접 호출 시 연구 미팅용 슬라이드를 만들거나 다듬는다. 분석만 요청하면 만들지 않는다.
---

- 기본은 연구 진행 보고다. 결과를 먼저 쓰고 조건·근거와 한계를 붙인다. 미확정 사항은 질문으로 끝내지 말고 미검증 범위나 후속 제안으로 구분한다. 예시는 배치와 문체만 참고한다.
- 원본은 보존하고 사본에서 수정한다. 수치·해석·출처와 편집 가능성을 유지한다. 불일치는 알린다. 발표자 노트는 결과물에서 뺀다.
- 흰색 16:9, 검정 글자, 왼쪽 위 굵은 제목 24pt, 본문 16pt, 수식 Cambria Math. 핵심 수치나 판단만 노란 형광펜으로 강조하고 회색 상자는 쓰지 않는다. 표본·단위·출처를 근거 곁에 두고 예시와 실측을 구분한다.
- 연구 그림과 MP4는 `paper-visualization`의 서체·색·비율을 유지한다. 원본을 그대로 삽입하고 새로 만들거나 고칠 때만 해당 스킬을 읽는다.
- 필요할 때만 [흐름](references/storytelling.md), [구성과 문체](references/slide-patterns.md), [서식](references/layout-spec.md)을 본다. 로컬 PPTX에는 [마스터](assets/template.pptx)와 [제작 도구](scripts/deck_kit.py)를 쓸 수 있다.
- 글을 바꾸면 상자 높이를 다시 맞춘다. 전 장을 렌더링해 글자와 상자 경계·정렬부터 확인하고 한글 누락, 영상 표지, 겹침·잘림, 수치·단위를 대조한다. PPTX는 [전체 검사](scripts/check_deck.py) `--renders`와 [글 상자 진단](scripts/textbox.py)을 쓴다. 수정 후 재검사하고 남은 제약과 글꼴 대체를 밝힌다.
