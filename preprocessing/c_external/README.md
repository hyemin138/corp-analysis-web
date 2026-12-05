# C 운임·통항 전처리

[대표 README](../../README.md)의 비공개 입력 스냅숏을 준비한 뒤 `research.run c-preprocess`를 실행합니다.

- `pipeline.py`: 저장된 원자료 정제와 출력 연결.
- `weekly.py`: KCCI·SCFI·CCFI 원 셀과 등록일 기반 정제.
- `market_inputs.py`: 주간 지수와 시장 특징·완전입력 창.
- `native.py`: 일별 통항 시계열·결측·시간 정렬.

입력·출력은 `--work-dir` 아래 `regime`입니다. 발표 가용일 등록일+1일(민감도+8일)은 가정이며 실제 과거 빈티지는 미검증입니다. 결측을 0이나 부분 주간 평균으로 대체하지 않습니다. 예측용 `forecast_data.py`는 `analysis/c_external/forecast`에 있으며 필요한 환율·Brent·lookup은 별도 비공개 입력입니다.
