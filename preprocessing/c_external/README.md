# C 운임·통항 전처리

[C 분석 README](../../analysis/c_external/README.md)의 비공개 입력 스냅숏을 준비한 뒤 `analysis.c_external.runner.run c-preprocess`를 실행합니다.

- `pipeline.py`: 저장된 원자료 정제와 출력 연결.
- `weekly.py`: SCFI·CCFI 원 셀 정제, 등록일+1일 가용일 정렬.
- `market_inputs.py`: KCCI 원 XLS·PortWatch 취득행 대사, KCCI 특징과 발표 전 7일 완전 통항창.
- `native.py`: 운임지수의 실제 관측 차분·28/84일 달력 창 특징과 과거 가용일 as-of 정렬.

입력·출력은 `--work-dir` 아래 `regime`입니다. 발표 가용일 등록일+1일(민감도+8일)은 가정이며 실제 과거 빈티지는 미검증입니다. 결측을 0이나 부분 주간 평균으로 대체하지 않습니다. 예측용 `forecast_data.py`는 `analysis/c_external/forecast`에 있으며 필요한 환율·Brent·lookup은 별도 비공개 입력입니다.
