# Figures

## Contents

- 15.1 Figure 1의 역할
- 15.2 Figure 1 구성 유형
- 15.3 Caption 작성법
- 15.4 Table 제목과 본문 연결
- 16.1 권장 순서
- 16.2 contribution의 병렬성
- 16.3 피해야 할 contribution
- 16.4 contribution 최소성 검사

## 15. Figure와 Table을 논증에 사용하는 방식

### 15.1 Figure 1의 역할

교수님 스타일에서 Figure 1은 다음 질문 중 최소 두 개에 답한다.

- 기존 방법이 무엇을 놓치는가?
- proposed perspective는 무엇이 다른가?
- 핵심 현상이 실제 데이터에서 보이는가?
- 주요 정량 또는 정성 결과는 무엇인가?
- 새 method가 가능하게 하는 추가 capability는 무엇인가?

### 15.2 Figure 1 구성 유형

#### 유형 A. Previous vs. Ours mechanism

기존 representation과 제안 representation의 입력 축 또는 처리 방향을 비교한다.

#### 유형 B. Motivating observation

real/fake, normal/anomaly 또는 condition별 distribution 차이를 보여준다.

#### 유형 C. Performance summary

여러 unseen dataset 또는 data-budget setting에서 제안법의 위치를 한눈에 보여준다.

#### 유형 D. Qualitative capability

기존법이 복원하지 못한 영역과 제안법의 결과, 추가 editability를 함께 보여준다.

### 15.3 Caption 작성법

Caption은 “그림에 무엇이 있다”보다 “그림이 어떤 주장을 지지한다”까지 적는다.

권장 구조:

1. figure의 비교 대상
2. 각 panel의 의미
3. 핵심 관찰
4. protocol 또는 metric 조건

```text
Comparison of [A] and [B]. The left panel shows ..., whereas the right panel .... Our representation captures ..., which is not reflected by .... All models are trained on ... and evaluated on ....
```

### 15.4 Table 제목과 본문 연결

- table title만으로 비교 축을 알 수 있어야 한다.
- 본문에서는 최고 수치만 말하지 말고 setting별 pattern을 설명한다.
- overall metric이 region-specific failure를 가릴 수 있으면 별도 metric을 둔다.
- ablation table의 row name은 Method의 component name과 일치시킨다.

---

## 16. Contribution bullet 작성법

### 16.1 권장 순서

#### Contribution 1. 문제 또는 관찰

```text
We identify/analyze/formulate [previously unrepresented gap] and show [why it matters].
```

#### Contribution 2. 핵심 framework

```text
We propose [framework], which [core mechanism and output].
```

#### Contribution 3. 추가 component, metric 또는 dataset

```text
We introduce [component/metric/dataset] to [specific purpose].
```

#### Contribution 4. empirical evidence

```text
Extensive experiments across [settings] demonstrate [bounded finding].
```

### 16.2 contribution의 병렬성

모든 bullet은 같은 문법 수준으로 시작하는 것이 좋다.

- `We identify ...`
- `We propose ...`
- `We introduce ...`
- `Experiments demonstrate ...`

### 16.3 피해야 할 contribution

- Method 설명을 세부 layer 단위로 잘게 쪼갠 bullet
- 실제 novelty가 아닌 implementation detail
- 본문이나 실험에서 독립적으로 검증되지 않는 claim
- 동일한 framework를 이름만 바꿔 두 번 제시
- 첫 bullet부터 SOTA 성능만 제시

### 16.4 contribution 최소성 검사

각 bullet에 대해 다음을 확인한다.

- 이 bullet이 없어지면 논문의 독립적인 기여 하나가 사라지는가?
- 해당 기여를 검증하는 section 또는 experiment가 있는가?
- 다른 bullet과 목적어가 중복되지 않는가?
- `novel`을 제거해도 무엇이 새로운지 이해되는가?
