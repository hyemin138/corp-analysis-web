# C EUMED 예측

EUMED 운임의 28일 뒤 변화를 11개 사양으로 예측·비교 (경보용, 용어는 [C 분석 README](../README.md) 참고)

## 파일 구성 (실행 순서)
| 파일 | 내용 | 실행 단계 |
|---|---|---|
| `forecast_data.py` | 기존 목표·특징 생성 (EUMED=(2×유럽+지중해)/3, 달력 28일 후 100×로그변화) | `c-features` |
| `forecast_models.py` | 기존 11사양 학습·예측·80% 구간 | `c-fit` |
| `analyze_forecasts.py` | MAE·방향·bootstrap/HAC/Holm·민감도 평가 | `c-evaluate` |
| `asof_fixed_train.py` | 기존 정보시점·고정훈련 비교 (사후 진단) | `c-evaluate`에서 자동 실행 |

- `forecast_models.py`는 학습 목표 성숙 조건·훈련 표준화·Ridge alpha 유지
- ARIMA·ETS 사양은 2025년 이전 개발 8원점에서 고정 후 이후 원점마다 재적합 (2025년 이전 원점은 기본 사양)

## 실행
- 환경 : Python 3.12·NumPy 2.3.5·pandas 3.0.1 (`requirements.txt`, [C 분석 README](../README.md)의 입력 계약 기준)
- 저장소 루트에서 `analysis.c_external.runner.run c-features → c-fit → c-evaluate` 순서로 실행
- 원 설계 잠금 두 파일을 함께 받은 경우에만 `c-features` 다음 `analysis.c_external.runner.prepare_lock` 실행
- 둘 다 없는 새 로컬 잠금은 원 잠금 재현과 구분

## 결과
- `forecast/results/` : 예측·평가·통계·민감도
- `audit/` : 일부 진단, `dashboard/` : 요약

## 주의
- 팀 ZIP 특징표만으로 `c-fit`·`c-evaluate`가 실행되지 않음 (원 필수 입력·파일 집합·잠금·lookup의 정확한 경로와 SHA는 공통 계약에 있음)
- 평가대상·실제값 확보 행만 비교 (전체 파일의 미실현 184행과 특정 EUMED 평가에서 제외한 행 수를 혼동하지 않음)
- 소급 스냅숏·가정한 발표지연은 실제 빈티지가 아님
- 핵심 수치(80원점·11사양의 Ridge MAE 약 14.349 등)와 다중비교 보정 결과는 [C 분석 README](../README.md)의 「핵심 결과」 참고
