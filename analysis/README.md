# analysis

정제된 데이터로 분석·가설 검증·예측 모델링을 수행하는 코드
- `data/`는 저장소에 없음. 팀 공유 ZIP을 루트 `data/`에 풀어 사용 (루트 README 「데이터 준비」)

## 폴더 구성
| 폴더 | 내용 | 결과 데이터 | 상태 |
|---|---|---|---|
| `a_company/` | A 회사 — 재무지표, 영업이익 감소 분해, 경쟁사 비교, 매출채권·현금흐름. 팀 데이터 재현(`reproduce_a.py`), 심층 회계 분석(`deep_reference/`) | `data/01_A_COMPANY/core·analysis_results/` | 있음 |
| `b_customer/` | B 고객산업 — 석유화학 수출 물량·단가·지역과 마진 비교 | `data/02_B_INDUSTRY/analysis_results/` | 있음 |
| `c_external/regime/` | C 외부환경 — 운임 상태 라벨·구간·전환, 통항 비교 | `_local/work/regime/` (C README 참고) | 있음 |
| `c_external/forecast/` | C 운임 예측 — 특징 생성(`forecast_data.py`), 11개 모델 비교 (경보용) | `_local/work/forecast/` (C README 참고) | 있음 |
| `c_external/runner/` | C 실행·검증 도구 — 단계별 실행, 입력·누수 검증, 재현 대조, 단위 테스트 | | 있음 |
| `d_strategy/` | D 경영전략 — A·B·C 결과 종합, KPI·기대효과 (코드 없음) | | |

- A·B·C 교차분석은 팀 결정으로 연구 범위에서 제외 (폴더 없음)

## preprocessing과의 구분
- `preprocessing/` : 원자료 정제·집계 (결과물 = `data/*/core/` 등 데이터 파일)
- `analysis/` : 정제된 데이터로 분석·검정·모델링 (결과물 = 수치, 표, 그래프, 결론)
- 표준화 등 학습 데이터 기준으로 계산하는 변환은 데이터 누수 방지를 위해 모델 코드 안에서 수행

## 실행
| 관점 | 실행 방법 |
|---|---|
| A | `python analysis/a_company/reproduce_a.py` (루트 `data/`를 바로 읽음, `a_company/README.md` 참고) |
| B | 원코드를 옮긴 참조용 코드로 경로가 원래 폴더 구조 기준임. `preprocessing/b_customer/` 결과 파일과 같은 폴더에서 실행 (`b_customer/README.md` 참고) |
| C | `python -m analysis.c_external.runner.run <단계>` (별도 입력 스냅숏 필요, `c_external/README.md` 참고) |

## 주의
- 서로 불러 쓰는 코드는 같은 폴더에 둠 (`a_build`·`a_figures`·`a_report`, `forecast_data`·`forecast_models`·`analyze_forecasts`)
- 코드가 저장하는 파일명과 팀 공유 데이터의 파일명이 다른 경우가 있음 (각 폴더 README의 파일명 대응표 참고)
- `__init__.py`는 C 코드를 `analysis.c_external...` 경로로 불러 쓰기 위한 빈 파일
- 보고서·발표·웹의 수치는 팀 공유 데이터의 분석 결과를 기준으로 함
- 웹 브리핑보드에 쓰는 분석 결과는 Supabase에 적재
