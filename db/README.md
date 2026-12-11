# db

Supabase(PostgreSQL) 데이터베이스 구조와 보안 설정입니다. 아래 SQL은 운영 중인 Supabase 프로젝트의 `public` 스키마를 2026-12-12에 카탈로그에서 그대로 내보낸 것이며, 데이터(행)는 포함하지 않습니다.

## 파일 구성

| 순서 | 파일 | 내용 |
|---|---|---|
| 1 | `01_tables.sql` | 테이블 37개(분석 36개 + `profiles`), 기본키·CHECK 제약 |
| 2 | `02_foreign_keys.sql` | 외래키 |
| 3 | `03_auth_profiles.sql` | `private.tw_is_admin()`, `public.sync_account_profile()`, `auth.users` 동기화 트리거 |
| 4 | `04_views.sql` | 분석 뷰 17개(`security_invoker = true`) |
| 5 | `05_rls_grants.sql` | RLS 활성화, 정책 37개, 권한 |

Supabase SQL Editor에서 1→5 순서로 실행하면 같은 구조가 만들어집니다. 빈 PostgreSQL 16에 `auth.users`·`auth.uid()` 대용 스텁을 두고 다섯 파일을 순서대로 적용해 테이블 37개, 뷰 17개, 정책 37개가 생성되고 트리거가 `profiles`에 역할을 반영하는 것을 확인했습니다.

## 웹 서비스에서의 역할

- **실행 중 웹이 직접 읽는 테이블은 `profiles` 하나입니다.** 관리자 화면의 회원 목록·역할 필터가 이 테이블을 조회합니다.
- A·B·C 분석 화면의 수치는 인증된 보고서 API가 제공하는 내장 HTML에서 나오며, 분석 테이블을 매 요청마다 조회하지 않습니다.
- 분석 테이블과 뷰는 팀 공유 데이터(`TAEWOONG_TEAM_DATA_FINAL`)의 정제 CSV와 같은 구조로 적재된 것으로(적재 스크립트는 저장소에 없음), 로그인한 사용자가 SQL·API로 같은 수치를 다시 조회할 수 있게 둔 보관용 구조입니다.

## 회원과 권한

| 항목 | 기준 |
|---|---|
| 역할의 원본 | `auth.users.raw_app_meta_data->>'role'` (`user` 또는 `admin`). 서버의 service role로만 변경 |
| `profiles.role` | 관리자 화면 조회용 사본. `sync_account_profile_trigger`가 가입·수정 시 원본 역할을 반영 |
| 관리자 판별 | `private.tw_is_admin()` (SECURITY DEFINER, `search_path` 고정). `private` 스키마는 API로 노출되지 않음 |
| `profiles` 조회 정책 | 본인 행, 또는 관리자이면 전체 |
| 분석 테이블·뷰 | 로그인 사용자(`authenticated`)만 SELECT. 쓰기 권한 없음 |
| 비로그인(`anon`) | 모든 테이블·뷰 권한 없음 |
| 뷰 | 전부 `security_invoker = true`라서 조회자의 RLS가 그대로 적용됨 |

service role 키는 서버 코드(`web/lib/auth/*`)에서만 쓰며 프론트엔드와 저장소에 포함하지 않습니다.

## 테이블 목록 (행 수는 2026-12-12 기준)

**회원**

| 테이블 | 행 | 설명 |
|---|---|---|
| `profiles` | 4 | 회원 id·이메일·역할·가입일 |

**A 회사 관점**

| 테이블 | 행 | 설명 |
|---|---|---|
| `companies` | 22 | 태웅과 비교기업, 비교군 분류(direct 등)와 근거 |
| `fiscal_periods` | 12 | 회계기간 기준표 |
| `financial_statements` | 110 | 기업·기간별 손익·재무상태·현금흐름과 파생 비율 |
| `accounting_bridges` | 89 | 영업이익 변화 분해(총이익·대손·기타 판관비) |
| `gross_profit_decomposition` | 8 | 매출총이익 순차·대칭 분해 |
| `segment_profitability` | 40 | 사업부문(종합물류 등) 매출·원가·총이익 |
| `segment_margin_quarterly` | 15 | 사업표 기반 분기 부문 마진(공시 위치 포함) |
| `working_capital_metrics` | 227 | 채권·회수일수·충당금 등 운전자본 지표 |
| `peer_cost_comparison` | 42 | 비교기업 원가율·이익률 비교 |
| `source_registry` | 444 | 원자료 출처 URL·SHA-256·수집시각 |
| `evidence_register` | 2,439 | 수치별 공시 원문 위치·발췌·검증 상태 |

**B 고객산업 관점**

| 테이블 | 행 | 설명 |
|---|---|---|
| `products` | 10 | HS 코드(390110·390120·390210 등) |
| `countries` | 170 | 상대국·지역·KCCI 노선 매핑 |
| `calendar_months` / `calendar_quarters` | 94 / 32 | 월·분기 기준표 |
| `trade_monthly` | 30,138 | 관세청 월별 품목·국가 수출입 |
| `quarterly_trade_margin` | 27 | 분기 수출 중량·단가·HHI와 태웅 종합물류 마진 |
| `product_region_quarter` | 1,249 | 품목×지역×분기 집계 |
| `region_summary` / `region_focus_change` | 7 / 13 | 지역 비중·HHI, 2025Q2→2026Q2 지역 변화 |
| `hypotheses` | 8 | 가설·반례·판정 기록 |

**C 외부환경 관점**

| 테이블 | 행 | 설명 |
|---|---|---|
| `market_dates` | 201 | KCCI 발표일 기준표 |
| `freight_series` / `freight_observations` | 14 / 2,814 | KCCI 노선별 지수 |
| `ports` / `portwatch_daily` | 4 / 1,314 | IMF PortWatch 해협 통항 |
| `market_features_weekly` | 201 | 시장 상태 분류용 주간 특징량 |
| `regime_labels` / `regime_runs` / `regime_transitions` | 201 / 62 / 53 | 시장 상태 라벨·연속구간·전환 |
| `correlation_tests` | 9 | 운임–마진 상관 검정(Holm 보정 포함) |
| `forecast_models` / `forecast_targets` | 11 / 3 | 예측 모델·대상 |
| `forecast_features` | 201 | 예측 입력 특징량 |
| `forecast_predictions` | 2,660 | 원점별 예측값·실제값·오차 |
| `forecast_metrics` | 76 | 모델별 MAE·RMSE·방향 정확도·구간 포함률 |

**뷰**: `v_a_*`(재무 KPI·이익 분해·부문·채권·비교기업), `v_b_*`(무역 상세·마진·지역·품목), `v_c_*`(운임 추이·통항·시장 상태·예측 결과·지표·EUMED 80원점 평가), `kcci_routes_weekly`, `portwatch_weekly`.

## 데이터 적재

팀 공유 데이터의 정제 CSV를 테이블별로 적재합니다. 외래키가 있으므로 기준표(`companies`, `fiscal_periods`, `calendar_*`, `products`, `countries`, `market_dates`, `freight_series`, `ports`, `forecast_models`, `forecast_targets`, `regime_runs`, `regime_transitions`)를 먼저 넣습니다.

## 참고

- Supabase 접속 키는 `.env.local`로 관리하며 저장소에 포함하지 않습니다(`.env.example` 참고).
- 회원 데이터(이메일)는 내보내지 않았습니다.
