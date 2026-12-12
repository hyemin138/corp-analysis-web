# C EUMED 예측

[C 분석 README](../README.md)의 Python 3.12·NumPy 2.3.5·pandas 3.0.1 환경과 입력 계약을 따릅니다. 저장소 루트에서 `analysis.c_external.runner.run c-features → c-fit → c-evaluate`로 실행합니다. 원 설계 잠금 두 파일을 함께 받은 경우에만 `c-features` 다음 `analysis.c_external.runner.prepare_lock`을 실행합니다. 둘 다 없는 새 로컬 잠금은 원 잠금 재현과 구분합니다.

- `forecast_data.py`: 기존 목표·특징 생성. EUMED=(2×유럽+지중해)/3, 달력28일 후 100×로그변화.
- `forecast_models.py`: 기존11사양 학습·예측·구간. 학습 목표 성숙 조건·훈련 표준화·Ridge alpha 유지. ARIMA/ETS 사양은 2025년 이전 개발 8원점에서 고정하여 이후 원점마다 재적합합니다(2025년 이전 원점은 기본 사양).
- `analyze_forecasts.py`: MAE·방향·bootstrap/HAC/Holm·민감도.
- `asof_fixed_train.py`: 기존 정보시점·고정훈련 비교.

팀 ZIP 특징표만 넣어 2·3단계가 실행된다고 보지 않습니다. 원 필수 입력·파일 집합·잠금·lookup의 정확한 경로와 SHA는 공통 계약에 있습니다. 출력은 `forecast/results/`이며 일부 진단은 `audit/`, 요약은 `dashboard/`입니다.

80원점·11사양에서 Ridge MAE 약14.349, Naive 약16.455, Ridge 방향정확도73.75%. 다중비교 보정 후 우월성 미확증입니다. 평가대상·실제값 확보 행만 비교하며 전체 파일의 미실현184행과 특정 EUMED 평가에서 제외한 행 수를 혼동하지 않습니다. 소급 스냅숏·가정한 발표지연은 실제 빈티지가 아닙니다.
