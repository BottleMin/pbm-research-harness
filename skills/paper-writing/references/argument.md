# Argument

## Contents

- 2.1 성능 gap보다 representation gap
- 2.2 숨은 가정을 드러내기
- 2.3 failure mode를 현상으로 보여주기
- 2.4 새 관점에 이름 붙이기
- 2.5 모듈과 문제를 대칭으로 구성하기
- 3.1 전체 논문 수준
- 3.2 반복되는 세 가지 storyline

## 2. 교수님 스타일의 핵심 논리 엔진

### 2.1 성능 gap보다 representation gap

교수님 논문은 “기존 방법의 성능이 낮다”보다 다음 질문을 선호한다.

> 기존 방법이 의사결정에 필요한 어떤 정보를 표현하지 못하는가?

예시는 다음과 같다.

- spatial frequency만으로는 pixel별 temporal inconsistency를 나타낼 수 없다.
- box-level confidence만으로는 어느 coordinate가 어느 방향으로 틀렸는지 나타낼 수 없다.
- reflection-only representation으로는 refraction을 재현할 수 없다.
- 입력 이미지 한 장의 appearance만으로는 정상 분포의 variation을 충분히 확장하기 어렵다.

이 프레임의 장점은 Method가 자연스럽게 나온다는 점이다. 표현 단위가 부족하면, 제안법은 그 단위를 추가하거나 분해하면 된다.

#### 권장 질문

- 기존 input에는 어떤 정보가 실제로 포함되어 있는가?
- 기존 representation은 그중 무엇을 보존하거나 버리는가?
- 기존 output이나 metric은 어떤 차이를 하나의 값으로 합쳐 버리는가?
- 실제 현장에서는 어떤 조건 때문에 그 차이가 중요해지는가?
- 누락된 축을 직접 측정하거나 모델링하려면 어떤 변수나 primitive가 필요한가?

### 2.2 숨은 가정을 드러내기

교수님 스타일에서 강한 Introduction은 선행 연구의 명시적 실패보다 **암묵적 가정**을 발견한다.

대표 형식은 다음과 같다.

> Existing methods successfully perform **X**, but implicitly assume **A**. This assumption becomes limiting when **B**.

여기서:

- `X`는 기존 방법의 성공한 능력이다.
- `A`는 기존 평가나 pipeline이 당연하게 취급한 조건이다.
- `B`는 그 조건이 깨지는 실제 상황이다.

#### 좋은 hidden assumption의 조건

- 기존 논문들의 input, output, evaluation protocol에서 확인할 수 있다.
- 단순한 수사적 비판이 아니라 재현 가능한 조건이다.
- 새로운 task 또는 metric이 왜 필요한지 설명한다.
- proposed method가 없어도 문제 자체가 독립적으로 성립한다.

#### 약한 hidden assumption

> Existing methods assume optimal observations.

`optimal`이 무엇인지 정의되지 않았고, 기존 연구가 실제로 그런 가정을 명시했는지 불분명하다.

#### 더 강한 형태

> Existing methods evaluate anomaly detection on images acquired under predefined viewpoints and illumination conditions, leaving the acquisition conditions outside the decision process.

입력과 평가 protocol에서 확인할 수 있는 가정을 기술하므로 더 방어 가능하다.

### 2.3 failure mode를 현상으로 보여주기

교수님 논문은 limitation을 개념어로만 말하지 않고 구체적인 failure pair를 사용한다.

- 같은 box-level confidence이지만 서로 다른 coordinate error
- 같은 영상 내용처럼 보이지만 서로 다른 style latent flow
- reflection은 표현하지만 refraction은 표현하지 못하는 장면
- 같은 결함이 한 조건에서는 보이고 다른 조건에서는 보이지 않는 상황

좋은 failure pair는 Figure 1로 시각화할 수 있어야 한다.

### 2.4 새 관점에 이름 붙이기

교수님 논문은 새 아이디어를 일반적인 표현으로 두지 않고, 비교 가능한 연구 단위로 명명한다.

- `pixel-wise temporal frequency`
- `style latent flow`
- `coordinate-wise alignment ratio`
- `directional displacement estimation`
- `variance-aware image generator`
- `refracted Gaussian`

이름은 다음 조건을 만족하는 것이 좋다.

1. 무엇을 다루는지 명사가 드러난다.
2. 기존 단위와의 차이가 이름에서 보인다.
3. Method, Figure, Table, Experiment에서 같은 용어를 반복 사용할 수 있다.
4. 지나치게 넓은 paradigm claim이 아니다.

### 2.5 모듈과 문제를 대칭으로 구성하기

Introduction에서 세 개의 문제를 제시했다면 Method에는 원칙적으로 세 개에 대응하는 해결 장치가 있어야 한다.

| Introduction의 하위 문제 | Method의 대응 | Experiment의 검증 |
|---|---|---|
| 정보 단위가 누락됨 | 새로운 feature/representation | 기존 표현과 직접 비교 |
| 필요한 영역을 특정하기 어려움 | attention/proposal/mask | module ablation과 visualization |
| 서로 다른 feature를 통합해야 함 | fusion/transformer/integrator | fusion variant ablation |
| 방향이나 세부 오차가 사라짐 | coordinate-wise/directional head | 새 metric 및 사례 분석 |
| 물리적 surface를 유지하기 어려움 | explicit plane/primitive | geometry ablation 및 region metric |

> [!tip] 대칭성 검사
> Method의 구성요소 하나를 지웠을 때 Introduction의 어떤 문제 문장이 해결되지 않는지 답할 수 있어야 한다. 답할 수 없다면 그 구성요소는 Introduction에서 동기가 부족하거나, 반대로 Introduction의 문제 목록이 과도하게 늘어난 것이다.

---

## 3. 논문 전체의 권장 흐름

### 3.1 전체 논문 수준

| Section | 교수님 스타일에서 담당하는 기능 | 독자가 얻어야 하는 답 |
|---|---|---|
| Title | 새로운 관점과 task를 동시에 제시 | 무엇을 새롭게 보고 어떤 문제를 푸는가? |
| Abstract | gap, mechanism, evidence를 압축 | 왜 필요하고 무엇을 했으며 무엇이 확인됐는가? |
| Introduction | problem distinction을 설득 | 기존 문제와 정확히 무엇이 다른가? |
| Related Work | 기존 축의 범위를 정리하고 경계 설정 | 어떤 계열과 겹치며 어디서 달라지는가? |
| Preliminary/Analysis | 핵심 관찰 또는 정의를 방법 이전에 입증 | 제안의 출발점이 실제로 존재하는가? |
| Method | 하위 문제와 구성요소의 대응을 설명 | 각 설계가 왜 필요한가? |
| Experiments | claim을 실험 단위로 분해 | 어떤 증거가 어느 주장을 지지하는가? |
| Conclusion | 문제, 방법, 증거, 범위를 회수 | 무엇이 해결됐고 어디까지 가능한가? |

### 3.2 반복되는 세 가지 storyline

#### Storyline A: 놓친 신호

> 기존 방법은 A를 사용한다 → B 신호는 포착하지 못한다 → B를 직접 추출한다 → B가 generalization에 기여함을 검증한다.

적합한 문제:

- 새로운 feature 또는 signal
- temporal/spatial decomposition
- latent behavior
- 특정 sensor modality

#### Storyline B: 잘못 합쳐진 평가 단위

> 기존 metric/output은 여러 종류의 오차를 하나로 집계한다 → 동일한 값 안에 다른 failure가 섞인다 → 더 세분화된 output과 metric을 정의한다 → 기존 범위도 aggregation으로 포함한다.

적합한 문제:

- calibration
- uncertainty
- localization
- multi-factor evaluation

#### Storyline C: 누락된 물리 또는 데이터 조건

> 기존 모델은 현상 A를 고려한다 → 실제 환경에서는 B도 동시에 발생한다 → 기존 representation으로 B를 유지하기 어렵다 → B를 명시적으로 모델링한다 → region-specific evaluation으로 검증한다.

적합한 문제:

- reflection/refraction
- lighting/material
- acquisition
- rare or insufficient data
