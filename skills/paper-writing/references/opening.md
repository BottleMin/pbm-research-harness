# Opening

## Contents

- 4.1 관찰된 제목 패턴
- 4.2 제목의 구성 원칙
- 4.3 제목 점검 질문
- 5.1 권장 move 구조
- 5.2 권장 문장 배치
- 5.3 교수님 스타일에 가까운 Abstract의 특징
- 5.4 피해야 할 Abstract
- 5.5 Abstract 자체 점검표
- 6.1 권장 7단락 구조
- 6.2 Introduction의 문단 연결 방식
- 6.3 Introduction에서 novelty를 세우는 방식
- 6.4 문제 단락의 품질 검사

## 4. Title 작성법

### 4.1 관찰된 제목 패턴

교수님 논문의 제목은 대체로 다음 중 하나다.

1. **기존 관점을 넘어서는 표현**
   - `Beyond A: B-based Task`
2. **새로운 신호를 활용하는 표현**
   - `Exploiting A for B`
3. **기존 문제를 다시 정의하는 표현**
   - `Rethinking A: A B Perspective`
4. **핵심 조건 또는 guidance를 앞세우는 표현**
   - `Text-Guided A for B`
5. **기억하기 쉬운 현상 중심 표현 + 기술적 부제**
   - `Through the Water: A for B`

### 4.2 제목의 구성 원칙

- 제목 앞부분은 **새 관점, 신호, 조건 또는 문제 재정의**를 제시한다.
- 뒷부분은 적용 task를 좁혀준다.
- 모델 이름만 단독으로 앞세우기보다 연구 차이를 설명하는 일반 명사를 포함한다.
- `novel`, `effective`, `robust` 같은 평가 형용사는 제목에서 가급적 피한다.
- `optimal`, `universal`, `general`은 실제 범위가 검증된 경우에만 쓴다.

### 4.3 제목 점검 질문

- 제목만 읽어도 기존 연구와 다른 축이 보이는가?
- Method 이름을 몰라도 문제의 차이를 이해할 수 있는가?
- 부제가 task와 input/output 범위를 과도하게 넓히지 않는가?
- 실제 실험이 제목의 범위를 모두 검증하는가?

---

## 5. Abstract 작성법

### 5.1 권장 move 구조

교수님 스타일의 Abstract는 보통 6–8개의 기능적 move로 구성된다.

| Move | 목적 | 핵심 질문 |
|---|---|---|
| A1. Context | task와 중요성 제시 | 무엇이 중요한가? |
| A2. Existing limitation | 기존 접근이 놓친 축 제시 | 무엇이 표현되지 않는가? |
| A3. Consequence | 그 공백의 실제 영향 설명 | 왜 이 문제가 중요한가? |
| A4. Proposal | 새로운 관점 또는 framework 제시 | 무엇을 제안하는가? |
| A5. Mechanism | 핵심 구성요소 2–3개 설명 | 어떻게 해결하는가? |
| A6. Evaluation | 평가 범위 제시 | 어디에서 검증했는가? |
| A7. Result | 핵심 결과와 범위 제시 | 무엇이 확인됐는가? |
| A8. Implication | 선택적으로 의미를 정리 | 어떤 가능성을 여는가? |

### 5.2 권장 문장 배치

#### Sentence 1: task 또는 현상

```text
[Task] is important for [practical or scientific purpose], but remains challenging under [specific condition].
```

첫 문장에서 모델 이름을 꺼내지 않는다. 독자가 문제를 먼저 받아들여야 한다.

#### Sentence 2: 기존법의 capability와 limitation

```text
Existing methods [what they do well], but they [specific missing capability].
```

`have limitations`로 끝내지 말고, 누락된 input, representation 또는 output을 명시한다.

#### Sentence 3: 실패 이유 또는 결과

```text
This limitation arises because [mechanism], causing [observable consequence].
```

이 문장은 새로운 방법이 왜 필요한지 닫아주는 역할을 한다.

#### Sentence 4: proposal

```text
To address this issue, we propose [framework/task/representation], which [core capability].
```

#### Sentences 5–6: 핵심 구성요소

```text
Our framework introduces [component 1] to [purpose 1].
It further employs [component 2] to [purpose 2].
```

#### Sentence 7: evaluation

```text
We evaluate the proposed approach across [datasets/settings/baselines], including [challenging scenario].
```

#### Sentence 8: result와 의미

```text
Experimental results demonstrate [specific result], while [secondary scope or capability].
```

### 5.3 교수님 스타일에 가까운 Abstract의 특징

- 시작 2–3문장 안에 gap이 나온다.
- proposal 이전에 failure mechanism이 최소 한 번 설명된다.
- method component는 이름과 목적이 함께 나온다.
- 평가 범위가 `various experiments`보다 구체적이다.
- 마지막 문장은 단순한 성능 수치보다 generalization, scope, editability 또는 downstream utility를 언급한다.

### 5.4 피해야 할 Abstract

#### 방법부터 시작하는 형태

```text
We propose an MLLM-based multi-agent framework with three modules ...
```

독자는 아직 왜 세 모듈이 필요한지 모른다.

#### 과장된 paradigm claim

```text
Recent MLLMs have enabled fully autonomous zero-shot inspection for arbitrary industrial objects.
```

입력, 행동, budget, 실제 acquisition, downstream evaluation의 범위가 정의되지 않으면 방어하기 어렵다.

#### 결과가 없는 평가 문장

```text
Extensive experiments are conducted to validate the method.
```

무엇을 어떤 조건에서 확인했는지가 없다.

### 5.5 Abstract 자체 점검표

- [ ] 첫 문장은 task를 설명하며 model name으로 시작하지 않는다.
- [ ] 기존 방법이 잘하는 점과 놓치는 점이 모두 있다.
- [ ] gap이 input, condition, representation, output 또는 metric 수준에서 구체적이다.
- [ ] proposal은 gap을 직접 해결한다.
- [ ] 각 component의 목적이 한 구절로 설명된다.
- [ ] evaluation setting이 최소 두 축으로 명시된다.
- [ ] `novel`, `effective`, `impressive`를 증거 없이 반복하지 않는다.
- [ ] 마지막 claim이 실제 실험 범위를 넘지 않는다.

---

## 6. Introduction 작성법

### 6.1 권장 7단락 구조

#### Paragraph 1. Task의 가치와 기존 성과

목적:

- 분야의 중요성을 설명한다.
- 기존 연구를 무시하지 않고 이미 달성한 능력을 인정한다.
- 너무 긴 사회적 배경 대신 기술적 문제로 빠르게 진입한다.

권장 흐름:

```text
[Task] has become important for [application].
Recent methods have substantially improved [existing capability] by [dominant approach].
```

교수님 논문에서는 사회 문제, safety-critical application, industrial data scarcity, realistic NVS 같은 실제 필요가 자주 첫 문단에 사용된다.

#### Paragraph 2. 기존 접근의 대표 가정

목적:

- 선행 연구들을 공통된 input, representation 또는 protocol로 묶는다.
- 단순한 논문 나열 대신 “현재 분야가 무엇을 기준으로 문제를 풀고 있는가”를 정의한다.

```text
Most existing approaches formulate the problem by [common formulation].
This formulation enables [capability], but treats [hidden factor] as [fixed/aggregated/given].
```

#### Paragraph 3. 구체적인 failure mode

목적:

- hidden assumption이 실제로 깨지는 상황을 보여준다.
- 가능하면 두 사례를 대조한다.
- Figure 1과 직접 연결한다.

```text
However, [two cases] can exhibit [same observed score/input] despite [different underlying errors].
As illustrated in Fig. 1, [specific example].
```

실제 응용 예시는 장식이 아니라 gap을 구체화해야 한다. Detection calibration 논문의 autonomous driving 예시처럼, 동일한 box-level score가 다른 거리 판단으로 이어질 수 있다는 식이어야 한다.

#### Paragraph 4. 왜 기존 표현으로 해결되지 않는가

목적:

- 단순히 기존 논문이 시도하지 않았다고 비판하지 않는다.
- 기존 input/output/representation 자체가 정보를 잃는 이유를 설명한다.

```text
This limitation cannot be resolved solely by [stronger version of existing approach], because [information loss or structural constraint].
```

강한 Introduction은 이 문단에서 “더 큰 모델이나 더 많은 데이터만으로는 왜 같은 문제가 남는가”에 답한다.

#### Paragraph 5. 새로운 문제 관점과 제안법

목적:

- Method 세부사항보다 새롭게 다루는 단위를 먼저 선언한다.
- 필요하면 task를 input-condition-action-output으로 정식화한다.

```text
To address this limitation, we reformulate [task] from the perspective of [new unit].
Given [input and condition], the goal is to produce [output] under [constraint].
```

#### Paragraph 6. 구성요소와 평가 개요

목적:

- 각 component가 앞 문단의 하위 문제에 어떻게 대응하는지 설명한다.
- 실험 설계가 claim을 어떻게 검증하는지 예고한다.

```text
Our framework consists of [component 1], which [purpose], and [component 2], which [purpose].
We evaluate [claim 1] under [setting 1] and assess [claim 2] across [setting 2].
```

#### Paragraph 7. Contributions

보통 3–4개의 bullet을 사용한다.

1. problem insight 또는 새로운 표현 단위
2. framework 또는 핵심 module
3. metric, dataset, auxiliary module 또는 practical capability
4. empirical result와 범위

### 6.2 Introduction의 문단 연결 방식

교수님 스타일은 문단 간 관계를 암시하지 않고 표지어로 드러낸다.

| 관계 | 권장 연결어 |
|---|---|
| 기존 성과 뒤의 공백 | `However,` / `Nevertheless,` |
| 두 접근의 차이 | `In contrast,` / `Unlike ...` |
| 문제에서 해결로 전환 | `To address this limitation,` |
| 추가 하위 문제 | `Furthermore,` / `In addition,` |
| 구체화 | `Specifically,` / `Concretely,` |
| 결과 | `As a result,` / `Consequently,` |
| 실험 근거 | `As shown in Fig. X,` / `Experimental results show ...` |

### 6.3 Introduction에서 novelty를 세우는 방식

교수님 논문에서 novelty는 보통 아래 중 하나다.

- **새로운 signal:** 기존 입력에 존재하지만 사용되지 않은 정보
- **새로운 granularity:** 기존 output이 합쳐 버린 세부 단위
- **새로운 physical factor:** 기존 모델이 명시적으로 다루지 않은 현상
- **새로운 task condition:** 기존 평가가 고정했던 조건을 의사결정 대상으로 전환
- **새로운 evaluation:** 기존 metric으로 구분되지 않는 차이를 측정

모델 구조가 새롭다는 설명은 이 뒤에 온다.

### 6.4 문제 단락의 품질 검사

다음 질문에 모두 답할 수 있어야 한다.

- 기존 방법의 input은 무엇인가?
- 기존 방법이 고정하거나 주어진 것으로 보는 조건은 무엇인가?
- 기존 output은 무엇인가?
- 기존 output이 구분하지 못하는 두 사례는 무엇인가?
- 그 실패가 실제 응용에서 왜 중요한가?
- proposed task의 input, condition, action, output은 무엇인가?
- proposed evaluation이 기존 evaluation과 어떻게 다른가?
