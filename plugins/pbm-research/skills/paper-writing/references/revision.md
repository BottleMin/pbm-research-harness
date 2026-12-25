# Revision

## Contents

- Pass 1. Problem-only pass
- Pass 2. Gap-mechanism pass
- Pass 3. Problem-method symmetry pass
- Pass 4. Claim-evidence pass
- Pass 5. Expression pass
- Pass 6. Figure-first pass
- Pass 7. Scope pass
- 20.1 논리
- 20.2 Method
- 20.3 Experiments
- 20.4 표현
- 20.5 Professor-style 최종 진단

## 19. 교수님 스타일로 수정하는 순서

### Pass 1. Problem-only pass

Method name, MLLM, architecture를 잠시 지우고 다음만 읽는다.

- task가 무엇인가?
- 기존 task와 어떤 조건이 다른가?
- 실패 사례가 재현 가능한가?
- output과 evaluation이 정의되어 있는가?

이 단계에서 문제가 독립적으로 설득되지 않으면 Method 문장을 늘리지 않는다.

### Pass 2. Gap-mechanism pass

각 limitation 뒤에 `왜?`를 붙인다.

```text
Existing methods fail to X.
```

만 있다면 다음을 추가한다.

```text
This occurs because Y representation aggregates/omits/fixes Z.
```

### Pass 3. Problem-method symmetry pass

Introduction의 하위 문제와 Method component를 표로 대응한다.

| Problem sentence | Component | Experiment |
|---|---|---|
|  |  |  |

빈 칸이 있으면 다음 중 하나다.

- 문제를 과도하게 주장함
- component의 동기가 없음
- 필요한 실험이 빠짐

### Pass 4. Claim-evidence pass

모든 강한 동사에 근거를 연결한다.

- `outperforms` → main table
- `generalizes` → unseen split 또는 cross-domain
- `captures` → probe/visualization/ablation
- `robust` → perturbation/sensitivity
- `model-agnostic` → multiple architectures

### Pass 5. Expression pass

- `effective`, `significant`, `impressive`를 검색한다.
- 수치, 조건, 구체적 capability로 교체한다.
- `However` 뒤가 실제 대조인지 확인한다.
- `this`와 `it`의 지시 대상이 명확한지 확인한다.
- 같은 개념의 용어가 바뀌지 않았는지 확인한다.

### Pass 6. Figure-first pass

- Figure 1이 핵심 gap을 보여주는가?
- contribution마다 대응 Figure/Table이 있는가?
- caption만 읽어도 비교 조건을 이해할 수 있는가?
- overall metric이 중요한 failure를 가리지 않는가?

### Pass 7. Scope pass

- title, abstract, contribution, conclusion의 범위가 일치하는가?
- 실험하지 않은 domain을 포함하지 않는가?
- future work를 현재 capability처럼 쓰지 않았는가?
- `first`, `optimal`, `arbitrary`, `universal`의 근거가 있는가?

---

## 20. 제출 전 체크리스트

### 20.1 논리

- [ ] 기존 방법의 성공 범위를 먼저 인정했다.
- [ ] 기존 방법의 공통 formulation 또는 assumption을 한 문장으로 설명했다.
- [ ] limitation이 추상적 성능 문제가 아니라 구체적인 정보 공백이다.
- [ ] 같은 기존 output 아래에서 달라지는 failure pair가 있다.
- [ ] failure가 발생하는 기술적 또는 물리적 이유를 설명했다.
- [ ] 새 task 또는 representation이 proposed architecture 없이도 이해된다.
- [ ] input, condition, action, output, evaluation이 정의되어 있다.

### 20.2 Method

- [ ] 각 component가 Introduction의 하위 문제 하나에 대응한다.
- [ ] 각 component의 input과 output이 명확하다.
- [ ] architecture 선택 이유가 현재 문제와 연결된다.
- [ ] 용어와 acronym이 일관된다.
- [ ] 사용 가능한 정보와 접근 금지 정보가 구분된다.

### 20.3 Experiments

- [ ] main comparison이 핵심 output을 평가한다.
- [ ] 새로운 signal 또는 hypothesis 자체를 검증한다.
- [ ] component-wise ablation이 있다.
- [ ] generalization claim에 적합한 split이 있다.
- [ ] robustness claim에 적합한 perturbation이 있다.
- [ ] qualitative 결과가 정량 결과와 같은 주장을 지지한다.
- [ ] negative result나 제한 조건을 숨기지 않았다.
- [ ] causal explanation의 증거 수준이 충분하다.

### 20.4 표현

- [ ] 첫 문단이 model name으로 시작하지 않는다.
- [ ] `However` 앞뒤가 정확히 대조된다.
- [ ] `To address ...` 뒤의 해결책이 바로 앞 gap에 대응한다.
- [ ] `novel`, `effective`, `robust`를 불필요하게 반복하지 않는다.
- [ ] `various`, `real-world`, `general`의 범위를 구체화했다.
- [ ] `first`, `optimal`, `arbitrary`는 검증된 경우에만 썼다.
- [ ] 표와 그림을 언급한 뒤 관찰과 해석을 분리했다.
- [ ] conclusion이 새로운 주장을 추가하지 않는다.

### 20.5 Professor-style 최종 진단

아래 질문 중 네 개 이상에 `예`라고 답할 수 있으면 교수님 논문의 논리 스타일에 비교적 가깝다.

- [ ] 새 모델보다 먼저 새 문제 또는 새 관찰 단위가 보이는가?
- [ ] 기존 방법이 왜 실패하는지 mechanism 수준에서 설명하는가?
- [ ] Figure 1이 논문의 핵심 차이를 압축하는가?
- [ ] 각 component가 하나의 명확한 문제를 해결하는가?
- [ ] 실험이 main performance 외에 intuition을 검증하는가?
- [ ] 강한 claim이 구체적인 조건과 근거로 닫혀 있는가?
