# Body

## Contents

- 7.1 관련 연구를 나누는 기준
- 7.2 Related Work 문단의 권장 구조
- 7.3 선행 연구를 비판할 때의 원칙
- 7.4 좋은 비교 문장
- 7.5 약한 비교 문장
- 8.1 언제 별도 Preliminary가 필요한가
- 8.2 Preliminary의 목적
- 8.3 권장 구조
- 8.4 인과 claim 주의
- 9.1 Method 첫 subsection
- 9.2 모듈 subsection의 내부 구조
- 9.3 교수님 스타일에 가까운 Method 문장
- 9.4 약한 Method 문장
- 9.5 명명 규칙
- 10.1 실험의 기본 철학
- 10.2 Experiment section의 권장 순서
- 10.3 결과 문단의 네 단계
- 10.4 결과 해석의 강도
- 10.5 교수님 스타일의 분석 실험
- 10.6 negative result 처리
- 11.1 Conclusion의 권장 구성
- 11.2 권장 골격
- 11.3 Limitations
- 11.4 Conclusion에서 피할 것

## 7. Related Work 작성법

### 7.1 관련 연구를 나누는 기준

교수님 논문은 보통 논문 이름보다 **정보의 종류 또는 접근 방식**으로 subsection을 나눈다.

- Spatial artifact-based vs. temporal artifact-based
- Image-level vs. video-level
- Deterministic vs. probabilistic detector
- Reflection modeling vs. refraction modeling
- Text-based anomaly detection vs. text-to-image generation

이는 Related Work 자체가 Introduction의 problem distinction을 강화하게 만든다.

### 7.2 Related Work 문단의 권장 구조

1. 해당 계열의 목적 정의
2. 대표 방법의 핵심 아이디어
3. 그 계열이 성공한 범위
4. 현재 문제에서 남는 공백
5. 제안법과의 정확한 차이

```text
[Category] methods aim to [capability].
Representative approaches [brief grouping].
These methods are effective for [supported setting].
However, they [specific limitation under our setting].
In contrast, our work [exact distinction without overclaiming].
```

### 7.3 선행 연구를 비판할 때의 원칙

- 실제 논문의 input, output, assumptions, evaluation을 근거로 쓴다.
- “아무도 다루지 않았다”보다 “어느 조건이 evaluation 밖에 있다”가 안전하다.
- 인접 연구가 유사한 component를 사용해도 task distinction이 다르면 이를 정확히 분리한다.
- 기존법이 해결하는 범위를 먼저 인정한다.
- 제안법이 해결하지 않는 기존 문제까지 우월하다고 말하지 않는다.

### 7.4 좋은 비교 문장

```text
While these methods model reflection during rendering, they do not explicitly reconstruct the refractive geometry of transparent water surfaces.
```

이 문장은 기존 capability와 남은 gap을 동시에 보존한다.

### 7.5 약한 비교 문장

```text
Existing methods are limited and cannot handle complex real-world scenarios.
```

`limited`, `complex`, `real-world`가 무엇을 뜻하는지 확인할 수 없다.

---

## 8. Preliminary Analysis와 Problem Formulation 작성법

### 8.1 언제 별도 Preliminary가 필요한가

다음 중 하나에 해당하면 Method 전에 preliminary analysis를 두는 것이 교수님 스타일과 잘 맞는다.

- 새로운 signal이 실제로 real/fake 또는 normal/anomaly를 구분하는지 먼저 보여야 할 때
- 새로운 metric이나 alignment definition이 필요한 이유를 수치적으로 보여야 할 때
- 데이터 생성의 핵심 가정을 correlation 또는 distribution 분석으로 지지해야 할 때
- 물리 모델이나 geometry formulation을 Method 이전에 정의해야 할 때

### 8.2 Preliminary의 목적

Preliminary는 방법을 홍보하는 작은 실험이 아니다. 다음을 증명해야 한다.

> 제안법이 없어도, 우리가 문제라고 주장하는 현상은 실제 데이터에서 관찰된다.

### 8.3 권장 구조

1. **Hypothesis:** 어떤 차이가 존재할 것으로 보는가?
2. **Measurement:** 그 차이를 무엇으로 측정하는가?
3. **Comparison:** 어떤 그룹 또는 조건을 비교하는가?
4. **Observation:** 실제로 어떤 pattern이 나타나는가?
5. **Implication:** 이 pattern이 어떤 representation을 요구하는가?

### 8.4 인과 claim 주의

Preliminary에서 상관관계를 관찰했다면 다음처럼 쓴다.

- 안전: `is correlated with`, `is associated with`, `suggests that`, `supports the hypothesis that`
- 강함: `causes`, `proves that`, `is the reason for`

강한 인과 표현은 intervention, controlled ablation 또는 독립적인 메커니즘 근거가 있을 때만 사용한다.

---

## 9. Method 작성법

### 9.1 Method 첫 subsection

Method 첫 부분은 architecture를 바로 설명하기보다 다음을 순서대로 정리한다.

1. input과 notation
2. task output
3. 사용 가능한 정보와 금지된 정보
4. 전체 pipeline의 주요 구성요소
5. 각 subsection과 구성요소의 대응

```text
Given [input], our goal is to predict/select/reconstruct [output] under [constraint].
The framework consists of three components. First, ... Second, ... Finally, ...
```

### 9.2 모듈 subsection의 내부 구조

각 모듈은 다음 다섯 문장 기능을 갖는 것이 좋다.

1. **Local problem:** 이 모듈이 없으면 무엇이 안 되는가?
2. **Input/output:** 무엇을 받아 무엇을 만드는가?
3. **Operation:** 핵심 계산은 무엇인가?
4. **Design reason:** 왜 이 연산 또는 구조를 선택했는가?
5. **Downstream role:** 다음 모듈이나 최종 output에 어떻게 쓰이는가?

### 9.3 교수님 스타일에 가까운 Method 문장

```text
To capture coordinate-specific localization errors, we re-encode the class confidence for each bounding-box coordinate.
```

목적과 operation이 한 문장에 함께 있다.

```text
The reflected and refracted primitives are rendered separately and combined using the learned soft mask.
```

representation의 역할과 결합 방식을 직접 설명한다.

### 9.4 약한 Method 문장

```text
We use a transformer because transformers have shown strong performance in many vision tasks.
```

현재 문제의 어떤 구조가 transformer를 필요로 하는지 설명하지 않는다.

### 9.5 명명 규칙

- 모듈 이름은 기능과 대응해야 한다.
- acronym은 첫 등장 시 full name과 함께 정의한다.
- 같은 대상을 `module`, `block`, `network`, `component`로 번갈아 부르지 않는다.
- Method와 Experiment table에서 같은 variant 이름을 쓴다.
- contribution bullet의 이름과 Method heading의 이름을 일치시킨다.

---

## 10. Experiments 작성법

### 10.1 실험의 기본 철학

교수님 스타일에서 실험은 하나의 leaderboard table이 아니라 **주장별 검증 묶음**이다.

| Claim | 필요한 실험 |
|---|---|
| 새 signal이 유효하다 | signal visualization, group statistics, signal-only baseline |
| 새 component가 필요하다 | component-wise ablation |
| fusion이 필요하다 | fusion variant comparison |
| domain generalization에 도움된다 | cross-dataset/cross-domain evaluation |
| 특정 환경 변화에 강하다 | perturbation or robustness evaluation |
| architecture에 종속되지 않는다 | multiple backbone/detector evaluation |
| 물리적 representation이 정확하다 | region-specific metric and qualitative comparison |
| hyperparameter에 민감하지 않다 | sensitivity analysis |
| 실사용 가치가 있다 | runtime, preprocessing cost, editability, limited-data setting |

### 10.2 Experiment section의 권장 순서

1. Datasets and evaluation protocols
2. Implementation details
3. Main comparison
4. Generalization or domain-shift evaluation
5. Component-wise ablation
6. Analytic or qualitative experiments
7. Robustness, sensitivity, runtime 또는 limitations

### 10.3 결과 문단의 네 단계

#### Step 1. 독자가 보아야 할 표나 그림 지정

```text
Table X compares ...
Figure Y visualizes ...
```

#### Step 2. 관찰 사실 기술

```text
Our method improves [metric] by [value] under [setting].
The performance remains consistent across [conditions].
```

#### Step 3. 비교 또는 예외 설명

```text
The gain is larger in [setting], whereas the difference is marginal in [setting].
```

#### Step 4. 설계와 연결

```text
This result suggests that [component] is particularly useful when [condition].
```

### 10.4 결과 해석의 강도

| 증거                  | 권장 표현                                                  | 피해야 할 표현                                |
| ------------------- | ------------------------------------------------------ | --------------------------------------- |
| 단일 table의 성능 상승     | `improves`, `is consistent with`                       | `proves the mechanism`                  |
| controlled ablation | `demonstrates the contribution of`                     | `fully explains`                        |
| visualization       | `shows that the model attends to`                      | `guarantees that the model understands` |
| cross-domain result | `supports generalization across the evaluated domains` | `generalizes to arbitrary domains`      |
| sensitivity study   | `remains stable within the tested range`               | `is insensitive to hyperparameters`     |

### 10.5 교수님 스타일의 분석 실험

분석 실험은 메인 table을 보조하는 것이 아니라 핵심 intuition을 독립적으로 확인한다.

- t-SNE로 feature separation을 시각화
- activation map으로 관심 영역 비교
- perturbation level별 성능 변화
- latent variance와 성능 관계
- water/non-water region을 분리한 재평가
- 여러 detector architecture에 동일한 post-hoc method 적용

### 10.6 negative result 처리

교수님 스타일을 더 신뢰성 있게 적용하려면 작은 성능 저하나 제한 조건도 숨기지 않는다.

```text
Although [variant] improves the seen-domain result, it reduces performance on unseen domains, indicating [trade-off].
```

```text
The difference is small in the overall-scene metric because [factor] obscures the region-specific error; the region-only evaluation reveals a clearer decline.
```

---

## 11. Conclusion과 Limitations 작성법

### 11.1 Conclusion의 권장 구성

1. 새로 정의하거나 다룬 문제
2. 핵심 representation 또는 framework
3. 주요 구성요소
4. 평가 범위와 확인된 결과
5. 선택적으로 실제 활용 또는 확장 가능성

최근 논문일수록 Conclusion이 짧고 범위가 명확하다. Abstract의 홍보 문구를 반복하기보다 무엇을 만들고 무엇을 확인했는지를 회수한다.

### 11.2 권장 골격

```text
We introduced [method/task], which addresses [specific gap].
The proposed framework [core mechanism] through [components].
Experiments on [datasets/settings] showed [bounded result].
```

### 11.3 Limitations

최근 스타일에서는 가정과 적용 한계를 명시적으로 적는 방향이 더 강하다.

좋은 limitation은 다음 세 가지를 포함한다.

1. 현재 가정: `Our method assumes ...`
2. 실패 범위: `Therefore, it cannot handle ...`
3. 확장 방향: `This limitation could be addressed by ...`

단, future work가 현재 결과를 이미 달성한 것처럼 보이면 안 된다.

### 11.4 Conclusion에서 피할 것

- 본문에 없던 새 component
- 실험하지 않은 domain으로의 일반화 claim
- 한계 없이 `robust`, `universal`, `arbitrary`를 반복
- 단순한 contribution bullet 복사
- 결과 수치 나열만으로 끝내기
