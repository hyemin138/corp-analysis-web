# preprocessing
원자료를 분석용 데이터(`data/*/core/` 등)로 정제하는 코드
- `data/`는 저장소에 없음. 팀 공유 ZIP을 루트 `data/`에 풀어 사용 (루트 README 「데이터 준비」)

## 폴더 구성
| 폴더 | 코드 | 결과 데이터 | 상태 |
|---|---|---|---|
| `a_company/` | DART 수집기 `collector.py`, 정제 `refine_p0_accounts.py`·`refine_p1_annual.py`·`refine_p2_receivables.py`, 기존 연구 참고용 `a_prepare.py`·`a_inspect_inputs.py` | `data/dart/` (원문·추출 표·정제 결과) | 있음 |
| `b_customer/` | `customs_trade.py`, `clean_trade_b.py`, `build_taewoong_margin.py`, `build_b_quarterly.py`, `build_country_region_map.py` | `data/02_B_INDUSTRY/core/` | 있음 |
| `c_external/` | `pipeline.py`, `weekly.py`, `market_inputs.py`, `native.py` | `_local/work/regime/inputs/` (`analysis/c_external/README.md` 참고) | 있음 |

- D 경영전략은 A·B·C 분석 결과를 사용하므로 전처리 폴더 없음
- 분석 코드가 바로 불러 쓰는 계산 코드는 분석 폴더에 함께 둠 (A 재무지표 `a_build.py`, C 예측 특징 `forecast_data.py`)

## 실행
| 관점 | 실행 방법 |
|---|---|
| A | 저장소 루트에서 `python preprocessing/a_company/collector.py ...` (기본 작업 경로 `data/dart/`, `--root`로 변경, DART 인증키 필요, `a_company/README.md` 참고) |
| B | 원코드를 옮긴 참조용 코드로 경로가 원래 폴더 구조 기준임. 모든 파일이 한 폴더에 있다고 가정하고 코드 폴더에서 실행 (`b_customer/README.md` 참고) |
| C | `python -m analysis.c_external.runner.run c-preprocess` (실행기가 이 폴더의 `pipeline.py`를 불러 실행, `analysis/c_external/README.md` 참고) |

## 주의
- 코드가 저장하는 파일명과 팀 공유 데이터의 파일명이 다른 경우가 있음 (각 폴더 README의 파일명 대응표 참고)
- 정제 결과는 이미 `data/`에 있으므로 분석만 확인할 때는 다시 실행할 필요 없음
- `__init__.py`는 C 코드를 `preprocessing.c_external...` 경로로 불러 쓰기 위한 빈 파일
