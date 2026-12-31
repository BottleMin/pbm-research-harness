---
name: meeting-presentation
description: 직접 호출 시 연구 미팅용 슬라이드를 만들거나 다듬는다. 분석만 요청하면 만들지 않는다.
---

- 새 자료는 [제작 도구](scripts/deck_kit.py)의 `Deck()`으로 만든다. 지정한 예시(`example=경로`), 작업 폴더의 `example.pptx`, [기본 서식](references/layout-spec.md) 순으로 적용한다. 기존 자료는 `Deck.open`으로 열어 편집 가능한 사본으로 저장한다.
- 결과·근거·한계를 짧은 보고체로 쓴다. 단위·출처는 근거 옆에 둔다. 예시의 내용·인적 정보, 회색 상자·각주·바닥글·노트는 넣지 않는다.
- 기본은 단일 컬럼에 주제별 한 상자다. 특별히 강조할 결과나 판단만 문장 전체에 노란 형광펜을 쓴다.
- 연구 그림과 MP4는 그대로 삽입한다. 새로 만들거나 고칠 때만 `paper-visualization`을 읽는다.
- 전 장을 렌더링해 [전체 검사](scripts/check_deck.py) `--renders`와 [상자 진단](scripts/textbox.py)을 실행한다. 예시와 대조해 서체·정렬·잘림·겹침·한글·영상 표지·수치를 확인한다. 수정 후 재검사하고 대체된 서체와 한계를 알린다.
- 필요할 때만 [흐름](references/storytelling.md)과 [문체](references/slide-patterns.md)를 본다.
