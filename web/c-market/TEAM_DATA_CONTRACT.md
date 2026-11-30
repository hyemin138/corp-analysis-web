# 공통 변수·공급 인터페이스 협의안

DB테이블·PK/FK·정규화·API URL·인증·Supabase·운영갱신을 확정하지 않는다. 기존 MarketDataProvider와 별도로 CrossAnalysisProvider.load(signal)→CrossData를 제공한다. 본 C 앱은 교차 데이터 실패의 영향을 받지 않는다.

|자료|한 행·기간|변수·단위와 연결|
|---|---|---|
|ABC분기|2023Q1~2026Q3 분기|b_*는 B전달값,tw_gl_gross_margin_pct는 사업표%. quarter로 같은 분기 정렬|
|ABC연간|FY2020~2025|a_*margin/growth는 분수. peer_median=10사,direct_median=6사,gap=10사대비. year 연결|
|BC월별|2023-01~2026-10|중량톤,share분수,KCCI pt,mean7척/일. year_month 연결. 주간 발표일의 월평균|
|B사업표마진|사업표×단일분기15개|금액천원,마진%. Q4=FY−M9누적,정정본 기준. 별도 전사GP/연결OPM과 구분|
|B무역분기|2020Q1~2026Q3|금액USD·중량톤·단가USD/kg·YoY%·dln자연로그. 합산비율과 단순평균 구분|
|국가집합|국가32개|국가코드·region·kcci_route 저자판단. 실제 항로/노출 아님. tw_sales_region 미사용|
|통계|방법×지표×표본|r·원p·방법별Holm9/미보고. 표본·방법·보정군을 키 의미에 포함|
|근거|가설8·근거4행|원 판정·반례·근거수준. H-B1만 B 단일 가설판정|

연도number,분기YYYYQn,월YYYY-MM,날짜YYYY-MM-DD,숫자는finite number,결측null,boolean은별도다. 식별 문자열은 보존한다. CrossData.fields에 원 단위·정의·계산근거를 두고 표시만 변환한다. plain ln은100ln,분수비율은%,이미%인 값은 재변환하지 않으며 HHI0~1은 그대로다.

schemaVersion=c-cross-review/1.0,approval=TEAM_REVIEW_ONLY,researchStatus=CONDITIONAL_REVIEW.19원입력·20배열·출처SHA/상대경로/행열/필드정의를 포함한다. 현재 고정판본의 표본수 검증은 API 갱신 때 재검토해야 한다. 원 스냅샷/CSV·개인경로·QA는 공개 Git에서 제외한다. 공식 DB·API가 준비되면 공급 계층을 교체하고 동일 회귀를 수행한다.

통항 c_cape_suez_log_ratio는 log1p(희망봉 mean7)−log1p(수에즈 mean7)의 기간평균입니다. 단순 로그비·퍼센트가 아니며 원 단위를 유지합니다. c_europe_relative는 유럽·지중해 대 미주의 평균 로그지수차입니다.
