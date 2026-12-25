## 17. 피해야 할 작성 패턴

### 17.1 circular limitation

```text
Fixed acquisition methods cannot determine acquisition conditions.
```

정의상 당연한 말이며 실제 연구 gap을 설명하지 못한다.

권장:

```text
Existing anomaly detectors operate on already-acquired images and therefore do not evaluate which viewpoint and illumination conditions should be selected before detection.
```

### 17.2 방법론이 problem보다 앞서는 문장

```text
MLLMs are powerful, so we use an MLLM to select views.
```

왜 view selection이 독립적인 문제인지, 무엇을 입력으로 받고 무엇을 출력하는지가 없다.

### 17.3 근거 없는 빈도 표현

```text
Most existing methods completely ignore ...
```

문헌 범위가 확인되지 않았다면 다음처럼 protocol 기반으로 쓴다.

```text
The evaluated AD benchmarks provide images under predefined acquisition conditions and assess detection after acquisition.
```

### 17.4 성능과 novelty 혼동

```text
Our higher AUROC demonstrates the novelty of the framework.
```

성능은 effectiveness를 지지하지만 problem novelty를 증명하지 않는다. Novelty는 input, condition, action, output, evaluation의 차이에서 설명해야 한다.

### 17.5 module inventory

```text
Our framework contains an MLLM, a memory module, a planner, three agents, and a controller.
```

구성요소의 수가 novelty를 만들지 않는다. 각 요소가 해결하는 정보 공백을 먼저 설명한다.

### 17.6 과도한 형용사

```text
Our highly novel and effective framework achieves impressive and robust performance.
```

권장:

```text
Our framework improves cumulative downstream AD performance under the evaluated acquisition budgets.
```

### 17.7 future capability를 현재 결과처럼 쓰기

현재 pipeline이 후보 조건에서 선택하는 방식이라면 자유로운 연속 공간 로봇 제어까지 달성했다고 쓰지 않는다. 현재 입력, action space, execution, re-observation 범위를 그대로 명시한다.
