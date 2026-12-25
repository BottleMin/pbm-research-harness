# 연구 프로젝트 운영 예시

## 최소 구조

```text
README.md                   설치, 데이터 준비, 기준 실험과 평가 명령
docs/README.md              폴더 역할, 실행 흐름, 설계 결정과 근거 (Git 추적)
src/                        재사용할 연구 코드
configs/baseline.json       기준 조건
tests/                      작은 입력과 회귀 테스트
data/README.md              데이터 취득 방법과 분할 버전
data/raw/                   원본 데이터 (Git 제외)
data/processed/             파생 데이터 (Git 제외)
runs/<run_id>/              실행별 산출물 (Git 제외)
reports/experiments.md      채택한 결과와 근거를 연결하는 색인
```

실제 수요가 생길 때만 notebooks/와 scripts/를 추가한다. 프로젝트가 이미 다른 이름을 쓰면 역할을 대응시킨다. 대용량 산출물은 별도 저장소에 백업한다. Git에서 제외한 파일은 Git으로 복구할 수 없다.

## 예시 변경

train.py, train_lr2.py, train_seed7.py가 각각 학습률과 seed만 다르면 train.py에서 두 옵션을 읽게 한다. 다른 전처리를 발견했다면 먼저 그 차이를 별도 옵션이나 모듈로 남긴다. 다음은 해당 CLI를 구현한 프로젝트에서의 예시다. 초기화 도구에는 학습 코드가 없다.

```sh
python train.py --config configs/baseline.json
python train.py --config configs/baseline.json --lr 0.0002
python train.py --config configs/baseline.json --seed 7
```

기본값 → 설정 파일 → 명시적 CLI 옵션 순으로 적용한다. 생략한 CLI 옵션이 설정을 덮지 않게 한다. 오타가 있는 키는 오류로 처리한다. 실험 조합이 많다면 sweep 정의 하나로 관리한다.

## 실행 기록

실행 ID는 UTC 시각과 임의 접미사로 구성하고 디렉터리를 배타적으로 생성한다. 기존 추적 도구가 있으면 해당 실행 ID를 활용한다.

- resolved.json에 최종 설정을 기록한다.
- manifest.json에 실행 ID, 시작 시각, 명령과 작업 경로, Git SHA와 dirty 여부, 데이터 버전과 분할 ID, seed, 환경 잠금 파일 버전, 주요 하드웨어, 상태를 기록한다. 토큰과 개인 경로는 가린다.
- metrics.json에 평가 세트, 지표 정의, 단위와 값을 기록한다. 로그와 체크포인트는 같은 실행 아래에 둔다.
- 의미 있는 결과는 reports/experiments.md에 가설, 비교 대상, 실행 ID, 코드 SHA, 결과, 한계, 지속적으로 접근 가능한 산출물 위치와 함께 남긴다.

예전 결과를 검증할 때 기록된 SHA가 유효한지 확인하고 필요하면 별도 경로에 `git worktree add --detach <새경로> <SHA>`로 코드를 준비한다. 기록된 환경과 데이터 버전, 최종 설정을 복원하고 새 실행 ID로 검증한다. dirty 실행은 당시 변경분이 확보된 경우에만 정확한 복원을 주장한다.
