---
name: meeting-presentation
description: "Only for creating or redesigning meeting slides, including ‘이번 주 미팅 자료 만들어줘’, ‘랩미팅 PPT로 정리해줘’, and ‘이 미팅 자료 리디자인해줘’. Require meeting context and a slide deliverable. Skip meeting minutes, reports, standalone figures, slide reviews, and unrelated presentations."
---

# 연구 미팅 자료

현재 요청과 대화에서 미팅용 발표자료 작성이나 리디자인이 목적일 때만 적용한다. ‘미팅 자료 만들어줘’는 별도 형식 지정이 없으면 슬라이드로 본다. 자료를 분석만 해 달라는 요청에는 적용하지 않는다.

## 작성 원칙

- 제공된 자료와 접근 가능한 관련 Obsidian 노트 등 연구 기록에서 이번에 결정할 질문과 근거를 찾는다. 사용자가 준 `example.pptx` 등 예시가 있으면 배치와 문체를 먼저 살핀다. 예시의 개인정보나 연구 결과를 새 자료에 옮기지 않는다.
- 질문, 검증 조건과 결과, 판단을 바꾼 근거와 한계, 다음 결정을 연결한다. [기승전결 예시](references/storytelling.md)는 흐름을 잡을 때 참고한다. 자료에 맞게 장수와 순서를 정하고, 뚜렷한 반전이 없으면 확인된 범위만 설명한다.
- 발표자 노트는 작성하지 않는다. 조건, 표본 수, 단위, 출처와 결론이 달라지는 한계는 해당 장에 남긴다. 상세 근거는 필요에 따라 부록에 둔다. 예시 계산과 실측을 구분한다.
- 리디자인은 원본을 보존하고 별도 사본에서 진행한다. 요청한 범위 안에서 수정하고 수치, 해석, 출처와 편집 가능성을 유지한다. 노트는 결과물에서 제외하고 원본에 남긴다. 수치가 어긋나면 임의로 정정하지 않고 근거와 함께 알린다.

## 배치와 편집

16:9 흰 바탕에 검정 글자, 왼쪽 위 24pt 굵은 주제명, 본문 16pt를 기본으로 한다. 한 영역의 소제목과 설명은 한 상자에 묶고, 그림이나 표 가까이에 판단을 짧게 적는다. 직접 만든 표와 차트, 글은 편집 가능하게 유지한다.

구성이 필요하면 [장 유형과 문체](references/slide-patterns.md), 정밀한 배치나 PPTX 편집은 [서식과 도구](references/layout-spec.md)를 참고한다. 현재 환경과 요청에 맞는 제작 도구를 선택한다. 로컬 PPTX용 [기본 마스터](assets/template.pptx)와 [제작 도구](scripts/deck_kit.py)는 선택 사항이다.

## 검수

전 장을 렌더링해 잘림, 겹침, 줄바꿈, 기호와 그림의 가독성을 확인한다. 원자료와 표·그림·본문의 수치 및 단위를 대조한다. 로컬 PPTX는 [전체 검사](scripts/check_deck.py)와 필요시 [글 상자 진단](scripts/textbox.py)을 활용한다. 높이와 겹침 추정은 렌더링과 편집 의도를 함께 보고 판단한다. 수정한 장은 다시 확인하고 남은 제약이나 글꼴 대체가 있으면 밝힌다.
