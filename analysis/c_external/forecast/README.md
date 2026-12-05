# C 운임 예측 모델링

> 코드는 담당자가 Pull Request로 추가할 예정 (아래는 추가할 파일과 구성 안내)

EUMED 운임의 28일 후 변화 예측 — 맞히기보다 변동 경보용

## 예측 설정
- 대상 : EUMED = (2 × KCCI 유럽 + KCCI 지중해) / 3
- 목표 : 달력 28일 후 100 × 자연로그 변화율
- 평가 : 과거 80개 원점 × 11개 모델 후향 평가

## 파일 구성 (실행 순서)
1. `forecast_data.py` : 예측 시점별 특징과 28일 뒤 정답 생성
2. `forecast_models.py` : 모델 학습·예측 (Naive, Momentum, ARIMA, ETS, Ridge 및 외생변수 조합)
3. `analyze_forecasts.py` : 오차·방향 정확도·다중비교 검정

- 2·3번이 1번을 불러 쓰므로 세 파일은 같은 폴더에 둠
- 1번 입력 중 `fx_daily.csv`, `brent_daily.csv`, `v4_information_lookup.json`은 패키지에 없어 지금은 특징표를 다시 만들 수 없음 (2·3번은 `data/04_C_FORECAST/targets/forecast_features.csv`로 실행 가능)

## 사용 데이터
- 입력 : `data/04_C_FORECAST/targets/forecast_features.csv` (코드 안 `inputs/forecast_features.csv`, `forecast_data.py` 결과)
- 결과 : 코드 안 `results/` → `data/04_C_FORECAST/predictions/`(`predictions_with_errors.csv` 등), `evaluations/`(`model_metrics.csv` 등)

## 결과 요약
- Ridge MAE 14.349 vs Naive 16.455 (12.8% 개선), 방향 정확도 73.75% vs 57.50%
- 다중비교 보정 후 유의하지 않음 (Holm p ≈ 0.32) → 계약 결정이 아닌 변동 경보 참고 신호로만 사용

## 주의
- 정확도는 `actual_available=true` 행만 집계 (미실현 184행 제외)
- 880행(80원점 × 11모델)을 880개 독립 표본으로 해석하지 않음
