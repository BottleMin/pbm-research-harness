# Language

## Contents

- 12.1 문단의 기본 해부
- 12.2 문장 길이와 정보 밀도
- 12.3 주어 선택
- 12.4 능동태와 수동태
- 12.5 반복을 활용하는 방식
- 12.6 문단 첫 문장
- 13.1 기존 연구의 성과를 인정할 때
- 13.2 limitation을 제시할 때
- 13.3 proposal을 소개할 때
- 13.4 메커니즘을 설명할 때
- 13.5 실험 결과를 말할 때
- 13.6 범위를 한정할 때
- 13.7 가급적 줄여야 할 표현
- 14.1 Claim ladder
- 14.2 claim과 필요한 증거
- 14.3 교수님 스타일을 유지하면서 과장을 줄이는 법

## 12. 문단과 문장 수준의 스타일

### 12.1 문단의 기본 해부

교수님 논문의 설명 문단은 대체로 다음 네 역할을 가진다.

1. **Topic sentence:** 문단의 주장
2. **Mechanism or evidence:** 그 주장의 이유 또는 작동 방식
3. **Contrast or consequence:** 기존법과 차이 또는 결과
4. **Bridge:** 다음 문단의 필요성

예시 골격:

```text
Existing calibration methods define localization accuracy at the box level.
This representation aggregates coordinate-wise deviations into a single score.
Consequently, predictions with different spatial errors can receive similar confidence.
This motivates a coordinate-wise formulation that preserves directional information.
```

### 12.2 문장 길이와 정보 밀도

- 핵심 주장 문장은 비교적 짧고 직접적이다.
- mechanism 문장은 `which`, `while`, `by -ing`를 사용해 길어지는 경향이 있다.
- 긴 문장을 연속으로 두기보다 claim sentence 뒤에 explanation sentence를 둔다.
- 하나의 문장 안에 새 용어를 세 개 이상 정의하지 않는다.

### 12.3 주어 선택

- 새 기여: `we`, `our framework`, `the proposed method`
- 기존 연구군: `existing methods`, `previous approaches`, 구체적인 category name
- 실험 사실: `Table X`, `Figure Y`, `the results`
- 메커니즘: 실제 module 또는 representation 이름

`it`, `this`, `they`가 무엇을 가리키는지 모호하면 명사를 반복하는 편이 낫다.

### 12.4 능동태와 수동태

새로운 연구 행위는 능동태가 기본이다.

```text
We introduce ...
We evaluate ...
We construct ...
```

절차 자체가 중요하거나 행위자가 중요하지 않을 때 수동태를 쓴다.

```text
The features are aggregated across frames.
The model is trained using ...
```

### 12.5 반복을 활용하는 방식

핵심 용어는 동의어로 바꾸지 않고 반복한다.

- `pixel-wise temporal frequency`를 뒤에서 임의로 `temporal spectral cue`로 바꾸지 않는다.
- `coordinate-wise confidence`와 `local confidence`를 정의 없이 혼용하지 않는다.
- `viewpoint–illumination condition`과 `observation condition`의 관계를 먼저 정의한 뒤 사용한다.

반면 평가 형용사는 반복하지 않는다.

- `effective`, `robust`, `significant`, `impressive`는 가능한 한 수치 또는 관찰로 교체한다.

### 12.6 문단 첫 문장

좋은 첫 문장은 문단의 작업을 선언한다.

```text
We analyze the robustness of the proposed representation under unseen perturbations.
```

약한 첫 문장:

```text
There are several interesting observations in this experiment.
```

---

## 13. 선호 표현 사전

### 13.1 기존 연구의 성과를 인정할 때

| 표현 | 적합한 상황 | 주의점 |
|---|---|---|
| `has demonstrated strong performance` | 충분한 선행 성능 근거가 있을 때 | `remarkable`보다 중립적 |
| `has significantly advanced` | 분야 수준의 발전을 말할 때 | 무엇이 발전했는지 목적어 필요 |
| `is effective for` | 지원되는 setting을 한정할 때 | 다른 setting까지 확대하지 않기 |
| `has been widely studied` | 실제로 문헌이 충분할 때 | citation 묶음 필요 |

### 13.2 limitation을 제시할 때

| 표현 | 의미 | 적합한 근거 |
|---|---|---|
| `overlooks` | 정보가 있지만 고려하지 않음 | input/protocol 확인 |
| `fails to capture` | representation이 차이를 보존하지 못함 | 분석 또는 사례 |
| `does not explicitly model` | 간접 효과는 가능하지만 명시 모델이 없음 | architecture 확인 |
| `is insufficient for` | 현재 단위만으로 특정 목적을 달성하기 어려움 | 비교 실험 또는 논리 |
| `is limited to` | 적용 조건이 구조적으로 제한됨 | 명시적 assumption |
| `aggregates ... into ...` | 세부 정보가 하나의 값으로 합쳐짐 | output definition |
| `treats ... as fixed/given` | 의사결정 대상이 protocol 밖에 있음 | task formulation |

### 13.3 proposal을 소개할 때

| 표현 | 용도 |
|---|---|
| `We propose ...` | 전체 framework, task 또는 주요 method |
| `We introduce ...` | 새 module, variable, dataset 또는 metric |
| `We present ...` | 전체 결과물이나 formulation을 중립적으로 제시 |
| `We develop ...` | 구현된 module/system의 구축을 강조 |
| `We reformulate ...` | 기존 task의 input/output/condition을 변경 |
| `We define ...` | metric, variable, alignment, state |

한 문단에서 모든 component에 `propose`를 반복하기보다 기능에 맞게 동사를 구분한다.

### 13.4 메커니즘을 설명할 때

| 표현 | 의미 |
|---|---|
| `explicitly models` | 기존에 빠진 현상을 구조에 포함 |
| `captures` | feature가 특정 variation을 보존 |
| `aligns` | 두 score, modality 또는 space의 대응 |
| `integrates` | 서로 다른 feature 또는 knowledge 결합 |
| `estimates` | 직접 관측되지 않는 quantity 예측 |
| `preserves` | 변환 후 유지되어야 할 특성 |
| `separates` | region, feature 또는 effect를 구분 |
| `aggregates` | 여러 단위의 정보 결합 |
| `re-encodes` | 기존 representation을 다른 단위로 변환 |

### 13.5 실험 결과를 말할 때

| 표현 | claim 강도 | 권장 상황 |
|---|---|---|
| `shows` | 중간 | 직접 관찰 가능한 결과 |
| `demonstrates` | 중상 | 여러 실험이 동일 주장을 지지 |
| `supports` | 중간 | hypothesis를 뒷받침하지만 확정하지 않음 |
| `suggests` | 낮음 | 제한된 증거 또는 해석 |
| `validates` | 높음 | 사전에 정의된 hypothesis와 적절한 protocol |
| `confirms` | 높음 | 반복되고 직접적인 증거 |
| `outperforms` | 객관적 | 동일 protocol의 수치 우위 |
| `achieves competitive performance` | 절제 | 최고는 아니지만 비슷한 수준 |
| `remains stable` | 범위 제한 | 테스트한 parameter/domain 범위 명시 |

### 13.6 범위를 한정할 때

```text
under the evaluated settings
across the tested datasets
for calm water surfaces
within the considered acquisition space
under a fixed acquisition budget
without access to defect annotations
across the evaluated detector architectures
```

이러한 범위 구절은 claim을 약하게 만드는 것이 아니라, 무엇을 실제로 증명했는지를 정확하게 만든다.

### 13.7 가급적 줄여야 할 표현

| 표현                             | 문제                  | 대체 방식                                   |
| ------------------------------ | ------------------- | --------------------------------------- |
| `very effective`               | 측정 대상이 없음           | 수치나 조건 제시                               |
| `impressive performance`       | 홍보성 표현              | `improves X by Y`                       |
| `significant advancement`      | 통계적 significant와 혼동 | 구체적 capability 설명                       |
| `outstanding generalizability` | 범위 과장               | 평가한 unseen setting 명시                   |
| `in various scenarios`         | 불명확                 | scenario 이름 나열                          |
| `real-world`                   | 지나치게 넓음             | 실제 dataset/capture condition 명시         |
| `optimal`                      | 전역 최적 보장 필요         | `effective`, `high-utility`, `selected` |
| `arbitrary`                    | 거의 무제한 claim        | 지원 범위 명시                                |
| `first`                        | 우선권 검증 필요           | 문제와 차이를 직접 기술                           |

---

## 14. Claim 강도 조절법

### 14.1 Claim ladder

| 단계 | 의미 | 예시 |
|---|---|---|
| L1. 기술 | 무엇을 했는지 | `We evaluate the model on three datasets.` |
| L2. 관찰 | 결과에 나타난 사실 | `The model achieves a higher AUC on CDF.` |
| L3. 연관 | 결과와 설계의 관계 | `The result suggests that temporal frequency contributes to cross-domain detection.` |
| L4. 일반화 | 여러 조건에서 반복 | `The method consistently improves performance across the evaluated domains.` |
| L5. 인과 | 구성요소가 결과를 발생시킴 | `The module improves performance by suppressing ...` |
| L6. 우선권/보편성 | 최초 또는 임의 조건 | `the first`, `generalizes to arbitrary objects` |

높은 단계로 갈수록 더 강한 증거가 필요하다.

### 14.2 claim과 필요한 증거

| Claim | 최소한 필요한 증거 |
|---|---|
| `improves performance` | 동일 protocol의 정량 비교 |
| `component contributes` | component-wise ablation |
| `captures a signal` | visualization + 통계 또는 probe |
| `is robust` | 명시된 perturbation 범위 |
| `generalizes` | 학습과 분리된 domain/object/generator |
| `model-agnostic` | 서로 다른 구조의 여러 model 적용 |
| `causes` | controlled intervention과 대안 설명 배제 |
| `first` | 체계적인 primary literature 검토 |
| `optimal` | objective, search space, optimality 조건 또는 oracle 비교 |

### 14.3 교수님 스타일을 유지하면서 과장을 줄이는 법

약한 표현만 쓰는 것이 답은 아니다. 다음처럼 **명확하지만 범위가 닫힌 문장**을 사용한다.

약함:

```text
Our method may be useful for generalization.
```

과장:

```text
Our method guarantees universal generalization.
```

권장:

```text
Our method improves cross-dataset performance on all five evaluated unseen datasets.
```
