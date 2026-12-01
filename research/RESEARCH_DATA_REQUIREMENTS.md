# 비공개 입력 계약

데이터는 이 PR에 없다. 기존 팀 연구 스냅샷과 동일 판본을 별도 전달받아 아래 경로에 둔다. 원 공시 HTML·운임 XLS·통항 취득행·모든 CSV/JSON 입력은 `_local/work` 아래에만 보관한다. 제공 권한과 공급자 이용조건은 자료 담당자가 확인한다. API 키는 필요 없다. 입력 누락은 재현 불가이며 빈 파일·0·가짜 자료로 대체하지 않는다.

## A 입력

기본 루트 `_local/work/a_company`:

|경로|형식·필수 내용|원 연구 판본|
|---|---|---|
|`sources/finance_*.html`, `sources/finance_sources.csv`|원 공시 HTML, 출처표 `file,url,filed,retrieved_utc,sha256`; EUC-KR/CP949 또는 UTF-8 원 바이트 보존|기존 ROOTCAUSE finance 캐시; 연결 FY25/Q3/H1·주석·사업표|
|`legacy_panel/raw/*.html`, `legacy_panel/access_log.json`|4개사 FY2020–25 공시 추가 캐시와 `source_id,status,url,sha256,retrieved_utc` 취득목록|기존 extended_analysis/01_A_peer_financial 캐시. `legacy_panel.py`의 ANNUAL/NOTES가 파일·표·열을 정의|
|`metric_inputs/dart_reports.json`|직접 3개사 기존 채택 report 목록: 아래 구조. `path`는 sources 내부 상대경로|기존 A/discovery의 한진·한익스프레스·CJ 연결 CFS section만 준비|
|`metric_inputs/financial_panel.csv`|원금액 FY 입력. `company_id,company,year,period,scope,currency,statement_source_id,edition,filed,role,statement_edition,statement_filed,cogs_sign_convention` + metrics.RAW의16계정|기존 competitor_market_v3/A/inputs. 110행 정규화 패널의 입력이지 교차표가 아님|
|`metric_inputs/legacy_peer_panel.csv`|`company_id,period,year,period_type,months,scope,currency`, 위 원금액·출처. M9만 지표 계산에 결합|extended_analysis의 원32행. 새 `a-legacy` 출력과 전61열 일치 확인|
|`metric_inputs/selection.csv`|`company_id,company,stock_code,role,fit_eligible`; role=`primary` 또는 `auxiliary`, fit_eligible=boolean(True/False)|원 A 동종기업 선정표; 연결이며 선정된 행만 포함. 직접 비교는 taewoong+hansol/intergis/kctc/hanjin/hanex/cj|
|`metric_inputs/business_classification.json`|`classes` 객체: 회사ID→기존 사업분류, `boundary_uncertain`: 회사ID 배열(필수)|최종 채택 사업분류; 재군집화하지 않음|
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

사업분류 구조 예시(스키마 설명이며 실제 채택 파일은 해시 대조):

```json
{"classes":{"taewoong":"target","hansol":"direct"},"boundary_uncertain":["kctc","hanex"]}
```

`cogs_sign_convention`은 원 FY 파일의 다음 **리터럴**을 유지한다. `reported signed expense (negative); revenue + cogs = GP`이면 원가·본표SGA의 부호를 뒤집고, `reported positive cost; revenue - cogs = GP`이면 그대로 양의 비용으로 쓴다. 다른 문자열은 runner가 거부한다. M9 채택 파일은 양의 비용 계약이다. 관측된 매출/원가/GP의 항등식(허용1원), 선정·연결 범위·중복키를 실행 전에 검사하고, 원 결측은 보존한다.

별도 추출은 scope=`separate`, sections.separate.url을 사용하되 **별도 --work-dir**에서 실행한다. 연결 전용 동결 `validate --area a`에는 별도 추출을 섞지 않는다. 회계범위별 최신 접수 비교열을 따로 보존하며 연결 자료가 없다는 이유로 별도 수치를 연결로 바꾸지 않는다. 2025/2026 동일9개월의 과거 BS 부재를 연말 BS로 채우지 않는다.

`legacy_panel/access_log.json`의 URL은 원 기록대로 KRX `.../external/YYYY/MM/DD/...` 또는 DART의 `rcpNo=YYYYMMDD...` 형식이어야 한다. 원 취득시각 `retrieved_utc`를 보존하고 로컬 복사 mtime은 `local_file_mtime_utc`로 분리한다. 실제 원문 SHA가 취득목록과 다르면 중단한다.

원문 필수 파일명의 **전수 목록과 SHA**는 [REPRODUCTION_MANIFEST.json](REPRODUCTION_MANIFEST.json)의 inputs에 있다. 예: `sources/finance_taewoong_25q3_business.html`, `finance_taewoong_24fy_other.html`, `finance_taewoong_q3_other.html`, `finance_taewoong_25q3_notes.html`을 생략하면 해당 단계가 중단된다. 이 목록은 값이 없는 파일 식별·판본 메타데이터이며 원자료 자체는 아니다.

|원 기간코드|패널 코드|의미/생성|
|---|---|---|
|FY24 / FY25|FY2024 / FY2025|연간 누적|
|25M9 / 26M9|2025M9 / 2026M9|동일9개월 누적|
|25H1 / 26H1|패널과 별도|반기 누적 사업표/검산|
|25Q3 / 26Q3|패널과 별도|3분기 단독; 사업표·현금흐름·처리량은 M9−H1, 전사PL은 원 단독분기 열|

|산출|회계범위·단위|
|---|---|
|패널·재무 연결|연결 전사 KRW(원문 천원·백만원은 배수 적용); 비율 fraction, METRICS의 ratio/times 구분|
|finance_bridges|금액 KRW, 성장률%, 비율 변화%p|
|finance_statements/4개사 원문 패널|gpm_pct/sga_pct/opm_pct와 *_pct_revenue는 %; 나머지 원금액은 KRW|
|종합물류 사업표|부문·종속법인·연결조정·합계를 구분; KRW(원표 천원×1,000), 마진 fraction|
|CFO·WC|KRW; 주석 정밀도1,000원/본표1원. 합계·하위항목 중복행은 비가산 표시|
|처리량 보조행|TEU이며 금액 합계/현금흐름 산출에서 제외|

## C 상태 입력

루트 `_local/work/regime/inputs`:

|파일|필수 컬럼·제약|판본/출처|
|---|---|---|
|`kcci_original.xls`|원 BIFF, header=1, `DATE,KCCI`와 ROUTES13항로. DATE YYYYMMDD|기존 extended_analysis의 원 XLS. 201발표일·14개 수치 대사|
|`kcci_canonical.csv`|`date,KCCI,KUWI,KUEI,KNEI,KMDI,KMEI,KAUI,KLEI,KLWI,KSAI,KWAI,KCI,KJI,KSEI`|원 스냅샷과 원 XLS 값 동일; 항로코드 추측 변경 금지|
|`raw/*.xls`|국가물류통합정보센터 BIFF XLS; 구분/운임지수/등록일과 빈4열, SCFI/CCFI 각395개|기존 사용 파일 **3개**(261120.xls=286행, 261120 (1).xls=304행, 261120(2).xls=200행; 합790). 전체 파일명·SHA는 manifest. 상충 원 헤더 보존, 경제적 단위는 index points|
|`portwatch_raw_records.csv`|`date,portid,n_container`; 동일키 상충값은 중단|기존 PortWatch 취득행. 새 수집 금지|
|`portwatch_canonical.csv`|`date,portid,portname,n_container,snapshot_at`|Suez/Panama/Bab/Cape 4경로, 7,064행. snapshot_at은 과거 공개시각 아님|
|`selected_cases.csv`|`case_id,role,start,end` 필수; start/end YYYY-MM-DD. date 열은 읽지 않음|최종 v4 사례 그대로. KCCI 발표일과 불일치하면 not_KCCI_release로 기록. 사후 설명용, 모형입력 아님|

`c-preprocess`가 `weekly_indices.csv`, `joined_features.csv`, `native_time_series.csv`를 만든다. 원래 frozen cluster-label 파일은 요구하거나 읽지 않는다. 핵심 지수는 양수, 날짜 키는 유일해야 한다. 등록일+1일/추가7일은 가정이다. 결측 보간을 하지 않으며 완전7일 통항 창을 사용한다.

PortWatch portid 매핑은 `chokepoint1`=Suez, `chokepoint2`=Panama, `chokepoint4`=Bab, `chokepoint7`=Cape다. 항로명을 portid에 대신 쓰지 않는다.

## C 예측 입력

루트 `_local/work/forecast`:

|경로|계약|
|---|---|
|`inputs/routes.csv`|원201발표일 `date,KCCI,KNEI,KMDI` 및 기존 항로열; regime KCCI 판본과 같아야 함|
|`inputs/weekly_indices.csv`|`series,observed_date,provider_registration_date,index_points`와 원 셀 계보. 원790행|
|`inputs/fx_daily.csv`, `inputs/brent_daily.csv`|`date,value` 일별 원 연구 환율·Brent 스냅샷. 양수 관측만, 발표지연 가정과 7일 평균. 새 빈티지로 바꾸지 않음|
|`inputs/v4_information_lookup.json`|날짜→`state`(level_state,direction_state,volatility_state,partial_freight_joint_state), `calibration_n,state_basis`; 원 v4 시점정보 lookup. 상태별 평가 분류용이며 Ridge 설명변수에 사용하지 않음|
|`RESEARCH_DESIGN.md`|원 v5 설계의 바이트 보존본. 새 보고서로 대체하지 않음|
|선택: `audit/design_lock.json`, `audit/implementation_amendment.json`|원 v5.1/R1 잠금 두 파일을 함께 전달받았을 때 prepare_lock 실행. `inputs/` 파일명 집합은 design_lock.source_hashes 키와 **정확히 일치**해야 함. 여분 파일 하나도 불일치. 잠금 파일·당시 봉인된 입력은 비공개 전달|

`forecast/inputs/weekly_indices.csv`는 **원 forecast 스냅샷으로 전달받는다**. regime 출력과 값은 검사하지만 CSV 재저장·수동 복사로 바이트를 바꾸면 원 잠금에 실패할 수 있다. routes.csv도 전달본이다. 두 단계가 같은 work-dir에 있으면 runner가 날짜·KCCI/EUMED 항로·weekly 값을 대조한다. `v4_information_lookup.json`은 원 v4 시점정보 전달본이며 이 패키지에서 생성하지 않는다. fx/Brent 역시 기존 전달본이다. `c-features`가 생성하는 것은 두 forecast_features CSV뿐이다.

잠금 두 파일이 모두 있으면 원 inputs 집합을 먼저 준비하고 `c-features` 후 `prepare_lock`, `c-fit` 순서다. **원 잠금 파일이 하나만 있으면** runner가 중단한다. 두 파일이 모두 없다면 원 설계와 필수 입력으로 새 잠금을 만들 수 있으나, 이는 원 잠금 사슬 재현이 아니다. 이 패키지가 생성한 새 design_lock은 code_hash=현재 이관 모델 파일 SHA로 식별하므로 amendment 없이 재실행할 수 있다(원/다른 코드의 lock 단독 파일은 거부). 원 결과와 compare하기 전 동일 판본 재현이라 표시하지 않는다. verify-inputs는 원 잠금 쌍만 ORIGINAL_PAIR로 보고 원 사슬 전용15항목을 검사하며, 새 잠금/무잠금이면 SKIPPED_NO_ORIGINAL_LOCK으로 남긴다. 전체 파일명·SHA는 REPRODUCTION_MANIFEST의 inputs에 있다.

## 기준 산출물과 대조

원 연구 담당자가 REPRODUCTION_MANIFEST의 comparisons 목록대로 **54개 기준 CSV**를 별도 `_local/reference/<output 상대경로>`에 제공해야 한다. `reference_source`는 원 위치 식별자다. 값은 Git에 없고 경로·SHA·비교 제외 주석 열만 있다. `research.run compare --reference-dir <폴더>`는 기준 SHA, 행/열, **기준값이 정수인 각 원소의 정확 일치**(같은 열에 소수가 있어도 동일)와 그 밖의 실수 절대오차≤1e-7(rtol=0), 행순서를 검사한다. market_states의 미채택 군집 주석만 제외하고 새 WC additivity 열만 추가 허용한다. 입력 없이 이 명령을 통과시킬 수 없다.

manifest의118개 중108개는 전달본,10개는 generated_by 단계의 생성본이다. 실행 전 verify-inputs(기본 delivered), 실행 후 --phase generated를 쓰고 전체 재확인은 --phase all이다. 원 잠금이 없는 경우 원 사슬 전용 파일을 제외한 검사라는 점을 보고서의 lock_kind/skip으로 구분한다. 날짜 정렬 후 비교하는 단계 간 routes/weekly 검사는 **정확 비교**이며 provider_registration_date도 양쪽을 날짜로 파싱한다.

누락 파일은 FileNotFoundError 등으로 중단한다. 원래 파일명을 유지하는 것은 기존 원점·선택·해시 잠금을 보존하기 위한 계약이다. 부분 입력 테스트는 합성 fixture로 별도 실행한다. ABC/BC 입력이나 B 수출 자료는 위 어떤 단계에도 필요 없다.
