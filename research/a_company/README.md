# A 기업진단

연결 재무제표 중심으로 FY2020–FY2025와 2025M9·2026M9를 구분한다. 현재 비교표는 태웅+직접 6개사 42개 FY 행이다. 별도재무제표 추출은 지원하되 연결 분석 패널에 섞지 않는다.

|단계|실행과 입력|출력|
|---|---|---|
|4개사 원문 추출|`research.run a-legacy`: `legacy_panel/raw`, `legacy_panel/access_log.json`, `sources`|`legacy_panel/peer_panel.csv` 32행, 계정별 원문 셀·단위·출처·결측·회계 연결|
|나머지 직접 3개사|`research.run a-dart`: `metric_inputs/dart_reports.json`, `sources`|`results/dart_extracted.csv` 18행, `results/dart_cells.csv`; 회사·범위·연도별 최신 접수 비교열 채택|
|FY25/M9·사업표|`research.run a-preprocess`: 공시 HTML|`inputs/finance_*.csv`: 연결 재무·대손·판관비·현금·사업표 추출|
|지표|`research.run a-metrics`: `metric_inputs`의 채택 FY 패널·동일9개월·선정·사업분류|`results/financial_panel.csv` 110행·73열과 `financial_bridges.csv`|
|분해·검산|`research.run a-analyze`: 최종 `inputs/financial_panel.csv`, `finance_*.csv`, 원문|A_로 시작하는 A 전용 분석 CSV 4종, `logs`의 비교기업·구성효과·CFO 연결|

`a-metrics`는 원 연구의 채택/분류 메타데이터를 포함한 입력 패널에서 지표를 계산한다. 원문 추출 결과를 판본 확인 없이 최종 패널에 자동 합치지 않는다. 재현 시 생성된 `results/financial_panel.csv`와 최종 `inputs/financial_panel.csv`가 같아야 하며, `source_cells`는 4개사 FY24행+3개사 FY18행의 252셀을 후자와 대사한다. 32행 원문 패널도 채택 `metric_inputs/legacy_peer_panel.csv`와 동일함을 확인했다. 보조기업을 포함한 110행 전체의 모든 원문을 이번에 전수 검수했다는 뜻은 아니다.

**생성/전달 경계:** `a-legacy`·`a-dart`는 원문에서 생성한다. `metric_inputs/financial_panel.csv`·선정·사업분류는 원 연구의 채택 입력으로 전달받으며, 보조기업을 포함한 이 FY 패널을 자동 조립하는 코드는 미포함이다. 그다음 지표 계산과 분해는 이관 코드로 재현한다. `validate --area a`는 생성32행·생성110행을 채택 파일과 실제 비교하고, 추출 CSV 42행의 키 집합과252셀을 검산한다. 이미 생성된 CSV를 읽는 검사이므로 원문 재추출을 대신하지 않는다. 새 실행에서 `a-legacy`, `a-dart`부터 수행한다.

비용 부호는 `cogs_sign_convention`으로 정규화한다. 알 수 없는 대손은 NA로 두며, 인터지스의 본표 밖 대손을 한 번만 포함한다. 금액 원문이 천원 단위이면 ×1,000하고 근거에 원 단위와 배수를 남긴다. 연간·M9 분모와 회계 범위는 보존하며 결측을 0으로 바꾸지 않는다.

순차·대칭 GP 분해는 Fraction으로 잔차를 검산한다. 사업표는 종합물류·종속법인·음수 연결조정과 합계를 구분한다. 종합물류 사업표 GP는 연결 전사 또는 별도 전사 GP와 범위가 다르다. 공시 사업표의 기존 오기 처리(원문 `(70,6667,134)` 등)는 `statements.py`의 원래 매핑대로 유지했다. 공식 정정공시를 새로 확보한 것이 아니다.

6개사 OPM 변화량 중앙값에서 태웅은 제외한다. 개별 변화량의 중앙값과 연도별 중앙값 차이는 다른 계산이다. 같은9개월 CFO 연결에는 주석 천원 반올림을 본표 원으로 조정하는 511원 잔차가 있다. 채권 조정을 운전자본 합계와 중복 합산하지 않는다.

남은 판본 조건: 한익스프레스 FY2022의 2023년7월 접수 소스 성격, 인터지스 FY2020 주주총회 첨부 비교열의 최종 판본 인정. 파일·셀 일치가 이 조건의 해소를 뜻하지 않는다. 비교기업의 사업구조와 대손 위치 차이도 검수 주석에 보존했다.

기간코드·회계범위·단위는 [입력 계약의 대응표](../RESEARCH_DATA_REQUIREMENTS.md)를 따른다. 별도 추출은 별도 work-dir에서 수행하고 연결 전용 동결 검산에는 넣지 않는다. runner의 guards는 M9 연결·선정·중복·부호 항등식, CFO 행 라벨·천원 반올림 상한과511원 조정을 확인한다. WC CSV는 합계·하위항목이 겹치므로 additivity=DO_NOT_SUM 표시를 읽고 단순 합계하지 않는다.
