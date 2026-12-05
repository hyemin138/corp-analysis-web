# 전처리 코드

[대표 README의 데이터 준비·실행 순서](../README.md)를 따릅니다. A·C는 저장소 루트에서 `research.run`과 `--work-dir`로 실행하며 코드의 개인 경로를 직접 고치지 않습니다.

- `a_company`: `legacy_panel.py`, `reports.py`, `statements.py`, `metrics.py`와 원문 표·계정 처리 모듈.
- `b_customer`: 기존 `customs_trade.py`, `clean_trade_b.py`, `build_taewoong_margin.py`, `build_b_quarterly.py`, `build_country_region.py` 및 B README 보존.
- `c_external`: `pipeline.py`, `weekly.py`, `market_inputs.py`, `native.py`. 저장된 KCCI·중국 운임·PortWatch 원자료 정제와 시점별 특징 연결.

팀 ZIP은 표준 결과이고 원문 캐시 전체가 아닙니다. 기존 채택 입력의 판본·부호·가용시점·결측을 유지합니다. 코드 출력 이름과 팀 ZIP의 표준 파일 이름은 다를 수 있으므로 입력 SHA 계약을 사용합니다.
