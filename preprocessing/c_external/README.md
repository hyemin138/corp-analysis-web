# C 외부환경 전처리

이 폴더에는 코드가 없음

## 이유
- KCCI·SCFI·CCFI·PortWatch 원자료 수집과, 이를 주간 특징표(`data/03_C_MARKET/freight/market_features_weekly.csv`)로 만드는 코드는 팀 공유 패키지에 포함되지 않음
- 정제 결과는 `data/03_C_MARKET/freight/`, `transit/`에 저장되어 있음
- 예측용 특징 생성 코드(`forecast_data.py`)는 예측 모델이 불러 쓰므로 `analysis/c_external/forecast/`에 둠

## 추가할 것 (C 담당)
- 원자료 → `market_features_weekly.csv`를 만드는 코드
- `forecast_data.py` 입력 중 없는 파일: `fx_daily.csv`, `brent_daily.csv`, `v4_information_lookup.json`
