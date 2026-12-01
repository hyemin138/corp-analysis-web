# 선별·이관 기준

기준 저장소 `hyemin138/corp-analysis-web`, `origin/main` SHA `d166d2d7ee5866d83b613194e78a97f3457d521f`에서 별도 clone·`feat/research-a-c-reproducibility` 브랜치를 만들었다. 기존 PR #2와 대시보드 브랜치를 출발점으로 사용하지 않았다.

채택 판본은 A 최종 독립 검수 release(2026-11-24), C Regime v4.1, Forecast v5.1/R1이다. 이전 군집·탐색·보조 보고서보다 실제 채택 산출물과 원 실행 코드를 우선했다. `SOURCE_CODE_MANIFEST.json`의 원본 SHA와 이관 SHA로 대응관계를 추적한다.

수정 범위는 작업 루트·패키지 import, 원 함수의 추출, 불필요한 보고/그림 호출 제거다. A의 최종 비교기업 주석 변경만 별도 함수로 보존했다. C 상태의 과거 군집 라벨/거리 주석은 제거했지만 상태 계산·임계값·구간·전환·통항·민감도는 유지했다. 출력 market_states의 빠진 열은 이 과거 실험 주석이고 수치 계산 열은 일치한다. 예측 설계 잠금은 코드 이관 해시를 추가 검증하며 입력/모델 사양 변화는 허용하지 않는다.

공개 코드 QA 후 `guards.py`에 잘못된 입력의 중단 조건을 추가했다(M9 범위·중복·비용부호·CFO 반올림·예측 양수/유한/유일키/단계 일치). 원 수치식·모델 사양은 바꾸지 않았다. legacy_panel.py는 취득 해시 불일치 중단과 원 취득시각 보존/복사 mtime 분리를 보완했다. WC 산출물에는 비가산 표시 열을 추가했다. 변경한 이관 파일은 manifest의 adaptation·destination SHA로 식별한다.

추가한 연결 코드는 `run.py`, `runtime.py`, `prepare_lock.py`, `preprocessing/reports.py`, C `preprocessing/pipeline.py`다. 최종 채택 변수 합집합을 명시적으로 사용하고 특징·모델을 재선택하지 않는다. `source_cells.py`, `validate.py`, `check_package.py`, 합성 테스트는 이번 변경의 경계·실행·원문 대사를 확인한다.

`reproduce.py`와 `REPRODUCTION_MANIFEST.json`은 원자료를 포함하지 않고 입력118파일·기준54CSV의 이름/해시/허용 메타 차이를 명시한다. verify-inputs·compare로 팀원이 같은 대조를 실행한다. A의 원문 추출표→보조기업 포함 채택 FY 입력 자동 조립은 미포함이며, 해당 채택 입력을 별도로 받아 지표 생성부터 재현한다. 이 범위를 README에 명시했다.

`research/`는 원 연구를 묶는 재현 패키지다. 저장소 기존 README의 preprocessing/analysis 담당 구분은 유지하고, 웹·DB와 독립 실행할 수 있게 원 연구 영역별로 묶었다. 원본 파일을 기존 대시보드·팀원 폴더로 복사하거나 기존 코드를 삭제하지 않았다.

## 제외

- B 담당자의 원 전처리/분석, ABC 분기·연간, B×C 월별, 회사 마진과 외부지표 상관·시차·다중비교·민감도, 교차 전용 조인/fixture/문서/Provider.
- 외부 원 CSV/JSON/XLS/HTML, 내부 스냅샷, 대시보드 번들, 모델 캐시, 결과·로그, venv·wheel·백업 ZIP.
- 최종 미채택 군집 실험, 과거68/62행 미복구 예측의 재생 코드, 일회성 runtime 다운로드·보고서/PDF·차트 생성.

C 독립 예측의 paired loss/HAC/bootstrap/Holm·상태별 오차·시점 민감도는 **포함**한다. 회사 마진 교차검정과 소유/입출력이 다르다. 기존 다른 연구 폴더에 있는 제외 기능은 수정·삭제하지 않았다.

## 재현 상태 정의

`FULL_REPRODUCED`: 실제 사본 입력으로 실행·대조. `REUSED_VERIFIED`: 코드·입력·출력 해시와 기존 검수 범위만 재사용. `TESTED_WITH_FIXTURE`: 합성 입력의 동작 검사. `BLOCKED_INPUT`: 입력/의존성 부재. `NOT_VERIFIED`: 이번에 검증하지 않은 내용. 서로 대체하지 않는다. 상세 상태는 재현 문서를 따른다.
