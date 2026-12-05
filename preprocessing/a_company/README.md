# A 공시 전처리

[대표 README](../../README.md)의 입력 계약·두 환경·명령을 사용합니다. `research.run a-legacy → a-dart → a-preprocess → a-metrics` 순서입니다.

- `legacy_extract.py`, `legacy_panel.py`: 기존4사 공시 캐시의 FY/M9 패널.
- `html_tables.py`, `dart.py`, `reports.py`: 저장된 직접3사 보고서 목록·HTML 표의 계정·원 단위 추출.
- `finance_tables.py`, `statements.py`: 손익·사업표·비용·채권·현금흐름 원문 정리.
- `metrics.py`: 채택 FY·M9 입력의 연결·부호·기간·평균 분모를 보존한 지표 계산.

입력 예: `a_company/metric_inputs/financial_panel.csv`, `legacy_peer_panel.csv`, `dart_reports.json`, 공시 HTML 캐시. 파일명·SHA 전수는 `research/REPRODUCTION_MANIFEST.json`에 있습니다. 원문·입력은 공개 저장소에 없으며 팀 ZIP만으로 모두 충족되지 않습니다. 다음 분석은 `analysis/a_company`입니다.
