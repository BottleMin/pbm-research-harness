# Ad

## Contents

- 18.1 AD의 교수님식 problem framing
- 18.2 AD Introduction 권장 흐름
- 18.3 AD Abstract 권장 골격
- 18.4 AD에서 특히 조심할 표현
- 18.5 AD Figure 1 권장 논증
- 18.6 AD contribution 권장 순서

아래는 예시 연구 설정이다. 현재 실험의 입력, 선택 가능 조건, 실측 여부, 예산 및 평가 시점을 확인한 뒤 적용한다.

## 18. AD 논문에 적용하는 방법


### 18.1 AD의 교수님식 problem framing

#### Prior capability

기존 IAD는 이미 획득된 영상에서 anomaly detection과 localization을 수행한다.

#### Hidden assumption

입력 영상과 그 viewpoint–illumination condition이 detection 이전에 주어져 있다.

#### Concrete failure mode

- 동일한 결함도 시점과 조명에 따라 관측 가능성이 달라진다.
- specular reflection, cast shadow, saturation, self-occlusion이 정상 표면을 anomaly-like하게 만들 수 있다.
- acquisition 단계에서 필요한 evidence가 관측되지 않았다면 downstream detector만으로 복구할 수 없다.

#### New task perspective

이미지에서 anomaly를 판정하는 문제와 분리하여, 제한된 budget에서 **어떤 실제 RGB 관측을 획득할 것인지**를 선택하는 문제로 정의한다.

#### Input-condition-action-output

| 요소 | AD에서 명시할 내용 |
|---|---|
| Input | inspection objective, target-object prior, 지금까지 실제로 획득한 RGB와 provenance |
| Unknown | 실제 defect의 존재, 위치, 외관 |
| Condition | limited acquisition budget, candidate or executable viewpoint–illumination space |
| Action | 다음 viewpoint–illumination condition 선택 및 실제 acquisition |
| Output | 선택·획득된 소수의 real RGB observation set |
| Evaluation | acquisition 완료 후 sealed downstream AD의 cumulative performance |

### 18.2 AD Introduction 권장 흐름

#### P1. 기존 IAD capability

```text
Industrial anomaly detection has advanced in identifying defects from already-acquired images using increasingly powerful visual representations.
```

#### P2. acquisition assumption

```text
However, existing formulations typically treat the observations and their acquisition conditions as given, leaving the choice of what to observe outside the detection process.
```

#### P3. physical failure mechanism

```text
This assumption is limiting because defect evidence is acquisition-dependent: viewpoint changes alter visible surfaces and projected defect extent, while illumination changes affect contrast, shadows, glare, and saturation.
```

#### P4. irrecoverability

```text
If the acquired observations do not contain sufficient evidence to distinguish a defect from normal appearance variation, a downstream detector cannot recover the missing visual information from the same images.
```

#### P5. new task

```text
We therefore study active viewpoint–illumination acquisition as a separate problem preceding anomaly detection.
```

#### P6. input, constraint, output

```text
Given an inspection objective and the RGB observations acquired so far, the system selects and executes a sequence of viewpoint–illumination conditions under a fixed budget, without access to the existence or location of actual defects.
```

#### P7. method and benchmark

여기에서 처음 MLLM, acquisition policy, benchmark를 소개한다. MLLM이 문제 자체처럼 보이지 않게 하고, **관측 조건의 utility를 추론하는 수단**으로 제한한다.

### 18.3 AD Abstract 권장 골격

```text
Industrial anomaly detection identifies defects from acquired images, but existing formulations typically assume that the observations are already given. This assumption leaves the acquisition conditions outside the decision process, even though viewpoint and illumination directly affect defect visibility and normal appearance variation. We study [precise task name], where an inspection system selects [output] under [budget and unknown-defect conditions]. To address this problem, we propose [framework], which uses [information] to [core capability] and executes [actual acquisition semantics]. The selected observations are evaluated only after acquisition using [sealed downstream evaluation]. Experiments across [conditions] assess [selection quality, cumulative performance, and relevant robustness axes].
```

### 18.4 AD에서 특히 조심할 표현

| 표현 | 사용 조건 | 권장 대체 |
|---|---|---|
| `optimal viewpoint-lighting selection` | global optimum 또는 oracle 정의가 있을 때 | `viewpoint–illumination selection under a limited budget` |
| `best view` | 무엇에 대한 best인지 metric이 정의될 때 | `effective observation set` / `high-utility condition` |
| `agentic` | 반복적인 observation–action loop가 실제로 있을 때 | one-shot이면 `MLLM-guided` |
| `zero-shot inspection` | target-specific training 없음과 실행 범위가 명확할 때 | `without target-specific acquisition training` |
| `detects defects` | acquisition agent가 직접 anomaly 판정할 때만 | `acquires evidence for downstream AD` |
| `generalizes to unseen objects` | object-disjoint evaluation이 있을 때 | `is evaluated on unseen objects` |
| `joint viewpoint-lighting optimization` | joint objective와 search가 실제로 정의될 때 | `coordinates viewpoint and illumination selection` |

### 18.5 AD Figure 1 권장 논증

Figure 1은 다음 세 패널로 구성하면 교수님 스타일과 잘 맞는다.

1. **Conventional IAD:** predefined observation → downstream AD
2. **Failure case:** 같은 물체/결함이 viewpoint–illumination에 따라 다른 evidence를 제공
3. **Proposed task:** limited-budget acquisition loop → selected real RGB set → sealed downstream AD

Figure만 보고도 MLLM의 내부 구조보다 **기존 detection task와 proposed acquisition task의 차이**가 먼저 보여야 한다.

### 18.6 AD contribution 권장 순서

1. acquisition condition을 decision variable로 다루는 task와 protocol
2. defect label 없이 observation utility를 추론하는 acquisition framework
3. 실제 viewpoint–illumination provenance를 보존하는 benchmark/evaluation setup
4. fixed, random, 또는 다른 acquisition baseline 대비 budget별 cumulative downstream AD 평가

실제 구현과 실험이 확정되지 않은 기여는 문구를 먼저 강하게 만들지 않는다.
