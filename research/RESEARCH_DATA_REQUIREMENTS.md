# 비공개 입력 계약

데이터는 이 PR에 없다. 기존 팀 연구 스냅샷과 동일 판본을 별도 전달받아 아래 경로에 둔다. 원 공시 HTML·운임 XLS·통항 취득행·모든 CSV/JSON 입력은 `_local/work` 아래에만 보관한다. 제공 권한과 공급자 이용조건은 자료 담당자가 확인한다. API 키는 필요 없다. 입력 누락은 재현 불가이며 빈 파일·0·가짜 자료로 대체하지 않는다.

## A 입력

기본 루트 `_local/work/a_company`:

|경로|형식·필수 내용|원 연구 판본|
|---|---|---|
|`sources/finance_*.html`, `sources/finance_sources.csv`|원 공시 HTML, 출처표 `file,url,filed,retrieved_utc,sha256`; EUC-KR/CP949 또는 UTF-8 원 바이트 보존|기존 ROOTCAUSE finance 캐시; 연결 FY25/Q3/H1·주석·사업표|
|`legacy_panel/raw/*.html`, `legacy_panel/access_log.json`|4개사 FY2020–25 공시 추가 캐시와 `source_id,status,url,sha256` 취득목록|기존 extended_analysis/01_A_peer_financial 캐시. `legacy_panel.py`의 ANNUAL/NOTES가 파일·표·열을 정의|
|`metric_inputs/dart_reports.json`|직접 3개사 기존 채택 report 목록: 아래 구조. `path`는 sources 내부 상대경로|기존 A/discovery의 한진·한익스프레스·CJ 연결 CFS section만 준비|
|`metric_inputs/financial_panel.csv`|원금액 FY 입력. `company_id,company,year,period,scope,currency,statement_source_id,edition,filed,role,statement_edition,statement_filed,cogs_sign_convention` + metrics.RAW의16계정|기존 competitor_market_v3/A/inputs. 110행 정규화 패널의 입력이지 교차표가 아님|
|`metric_inputs/legacy_peer_panel.csv`|`company_id,period,year,period_type,months,scope,currency`, 위 원금액·출처. M9만 지표 계산에 결합|extended_analysis의 원32행. 새 `a-legacy` 출력과 전61열 일치 확인|
|`metric_inputs/selection.csv`|`company_id,company,stock_code,role,fit_eligible`|원 A 동종기업 선정표; 태웅+직접6 기준을 보존|
|`metric_inputs/business_classification.json`|`classes` 객체: 회사ID→기존 사업분류|최종 채택 사업분류; 재군집화하지 않음|
|`inputs/financial_panel.csv`|최종 채택 110×73 패널. metrics.py의 keep 목록이 전체 스키마|최종 독립 검수 release/references/financial_panel.csv; `a-metrics` 출력과 모든 열 대사|
|`inputs/finance_statements.csv`, `finance_bridges.csv`, `finance_segments.csv`, `finance_sga_note.csv`, `finance_cash_ar_volume.csv`|`a-preprocess` 생성. 사업표는 `period,segment,revenue_krw,cogs_krw,gp_krw`; 현금표 `period,metric,value,unit,source`|원 finance 표·계정 매핑. 단위가 TEU인 행을 재무현금 합계에 섞지 않음|

```json
[
  {
    "company_id": "<기존 회사 ID>", "company": "<회사명>",
    "scope": "consolidated", "path": "sources/<원문 source_id>.html",
    "report": {
      "year": 2025, "title": "<원 접수 판본명>", "rcp": "<원 접수번호>",
      "sections": {"cfs": {"url": "<공식 원문 URL>"}}
    }
  }
]
```

별도 추출은 scope=`separate`, sections.separate.url을 사용한다. 회계범위별 최신 접수 비교열을 따로 보존하며 연결 자료가 없다는 이유로 별도 수치를 연결로 바꾸지 않는다. 2025/2026 동일9개월의 과거 BS 부재를 연말 BS로 채우지 않는다. 음수 비용은 원문 부호를 보존한 뒤 `cogs_expense`에 정규화한다. 날짜는 FY·M9를 구분하고 금액은 정수 KRW, 비율은 fraction 또는 명시한 %/%p다.

## C 상태 입력

루트 `_local/work/regime/inputs`:

|파일|필수 컬럼·제약|판본/출처|
|---|---|---|
|`kcci_original.xls`|원 BIFF, header=1, `DATE,KCCI`와 ROUTES13항로. DATE YYYYMMDD|기존 extended_analysis의 원 XLS. 201발표일·14개 수치 대사|
|`kcci_canonical.csv`|`date,KCCI,KUWI,KUEI,KNEI,KMDI,KMEI,KAUI,KLEI,KLWI,KSAI,KWAI,KCI,KJI,KSEI`|원 스냅샷과 원 XLS 값 동일; 항로코드 추측 변경 금지|
|`raw/*.xls`|국가물류통합정보센터 BIFF XLS; 구분/운임지수/등록일과 빈4열, SCFI/CCFI 각395개|기존 사용 파일2개만. 상충된 원 단위 헤더는 보존하고 경제적 단위는 index points|
|`portwatch_raw_records.csv`|`date,portid,n_container`; 동일키 상충값은 중단|기존 PortWatch 취득행. 새 수집 금지|
|`portwatch_canonical.csv`|`date,portid,portname,n_container,snapshot_at`|Suez/Panama/Bab/Cape 4경로, 7,064행. snapshot_at은 과거 공개시각 아님|
|`selected_cases.csv`|`case_id,date` 외 원 사례 메타데이터|최종 v4 입력 그대로. 사례 선정은 사후적 설명용이며 모형입력이 아님|

`c-preprocess`가 `weekly_indices.csv`, `joined_features.csv`, `native_time_series.csv`를 만든다. 원래 frozen cluster-label 파일은 요구하거나 읽지 않는다. 핵심 지수는 양수, 날짜 키는 유일해야 한다. 등록일+1일/추가7일은 가정이다. 결측 보간을 하지 않으며 완전7일 통항 창을 사용한다.

## C 예측 입력

루트 `_local/work/forecast`:

|경로|계약|
|---|---|
|`inputs/routes.csv`|원201발표일 `date,KCCI,KNEI,KMDI` 및 기존 항로열; regime KCCI 판본과 같아야 함|
|`inputs/weekly_indices.csv`|`series,observed_date,provider_registration_date,index_points`와 원 셀 계보. 원790행|
|`inputs/fx_daily.csv`, `inputs/brent_daily.csv`|`date,value` 일별 원 연구 환율·Brent 스냅샷. 양수 관측만, 발표지연 가정과 7일 평균. 새 빈티지로 바꾸지 않음|
|`inputs/v4_information_lookup.json`|날짜→`state`(level_state,direction_state,volatility_state,partial_freight_joint_state), `calibration_n,state_basis`; 원 v4 시점정보 lookup. 상태별 평가 분류용이며 Ridge 설명변수에 사용하지 않음|
|`RESEARCH_DESIGN.md`|원 v5 설계의 바이트 보존본. 새 보고서로 대체하지 않음|
|선택: `audit/design_lock.json`, `implementation_amendment.json`|원 v5.1/R1 잠금 두 파일을 함께 전달받았을 때 prepare_lock 실행. 원 입력 폴더의 **모든 파일** 해시가 설계 잠금에 포함됨. 당시 함께 봉인됐지만 실행하지 않는 과거 입력도 필요할 수 있음. 이 파일들은 비공개 보존용이며 PR에는 없음|

설계 잠금이 없다면 비공개 원 설계와 필수 입력으로 실행하여 새 잠금을 만들 수 있다. 이 경우 결과·해시를 기준 결과와 대조하기 전까지 동일 판본 재현이라 표시하지 않는다. `c-features`는 두 예측특징 CSV를 입력 폴더에 생성한다. 저장값·시각·실제값 여부·모델 결과는 전부 비공개 작업 폴더에 남는다.

누락 파일은 FileNotFoundError 등으로 중단한다. 원래 파일명을 유지하는 것은 기존 원점·선택·해시 잠금을 보존하기 위한 계약이다. 부분 입력 테스트는 합성 fixture로 별도 실행한다. ABC/BC 입력이나 B 수출 자료는 위 어떤 단계에도 필요 없다.
