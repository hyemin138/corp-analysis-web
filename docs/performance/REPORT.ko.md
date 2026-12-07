# 웹서비스 성능 개선 검토 보고서

2026-12-07 · 기준 main `6f82d78a97b309b703daf6bf222554106e2ea14f` · 브랜치 `feat/web-performance-optimization`

**로컬 프로덕션 비교:** A→B 70.0%, B→C 41.9%, C→D 68.1%, D→A 16.8% 단축. 분석 문서 요청 50→10회, 압축 응답 본문 약 129.09→25.81MB(80.0% 감소). 메인→A 첫 진입은 실질적 개선 없음. **PR: 원격 push 전 검토 중.** 운영 개선율을 뜻하지 않는다.

## 1. 기존 구조와 조사 범위

실제 코드는 Next.js 16.4.6(App Router), React 19, Supabase SSR/Auth, Recharts이다. A·B·C·D는 각각 별도 React 차트를 조회하는 구조가 아니라, 인증된 `/api/dashboard-report`가 제공하는 하나의 통합 HTML(12,516,739바이트)을 iframe으로 표시한다. 통합 문서의 C에 React/ECharts 번들과 JSON 8,300,025바이트가 들어 있고, 내장 PDF는 base64 2,754,040바이트이다. A·B·D는 문서 내 스크립트로 동작한다.

| 영역 | 실제 구현과 데이터 흐름 | 조사·검증 |
|---|---|---|
| 첫 접속·로그인 | `/` 세션 확인→로그인 또는 executive 리디렉션, 사용자/관리자 로그인 서버 액션 | 운영 사용자 로그인·로그아웃, 로컬 두 역할 |
| 공통 헤더·메뉴·설정 | protected 서버 레이아웃과 Sidebar, account | 메뉴·뒤로/앞으로·계정 설정·역할 전환 |
| 메인 | 독립된 oil/exchange-rates/freight 3개 요청→패널 상태→Recharts, 과거 환율은 추가 폴링 | 운영 초기 3차트·후속 로딩 구분, 로컬 기간·항로/지수·CSV·오류 복구 |
| A | 내장 재무지표·이익 분해·사업부문·매출채권·현금흐름·경쟁기업 비교 | 표시 텍스트·스크립트·SVG·앵커 대조 |
| B | 내장 수출중량/금액·단가·마진·목적지·집중도 | 표시 텍스트·스크립트·SVG 대조 |
| C | 내장 market/context/compare/forecast, ECharts·연구 스냅샷 | 화면·차트·수치 텍스트·전체 JSON 해시 대조 |
| D | 4전략·KPI·실행방안·시뮬레이션 | 기본값·계산 결과·재방문 입력 유지 |
| 관리자 | profiles 20행 페이지 조회와 Auth 사용자 상태 결합 | 일반 사용자 접근 거부·관리자 로그인/메뉴만 실행. 실제 회원 조회·변경은 BLOCKED |

별도 핵심 요약·마이페이지 외 추가 설정 화면은 확인되지 않았다. C의 `cross`·`conclusion` 앵커는 기존 통합 보고서에서 market로 처리된다. 과거 PR의 다른 앱이나 사용하지 않는 6화면을 현재 기능으로 간주하지 않았다. `db/`는 README와 ERD 안내 수준이며 실행 가능한 스키마·인덱스·RLS SQL은 없다. 분석 데이터는 이 경로에서 Supabase 테이블을 조회하지 않는다. 관리자 profiles 조회를 분석 병목으로 잘못 분류하지 않았다.

## 2. 확인한 병목과 구현

기존 `embedded-report.tsx`는 분석 구분과 앵커를 iframe key로 사용한다. 분석 메뉴마다 문서가 해제되어 인증→파일 읽기→대형 HTML 전송→파싱→PDF 초기화→해당 차트 초기화가 반복된다. 보고서 내부 이동 연결도 `parent.location.assign`으로 상위 앱 전체를 다시 연다. 운영의 실제 분석 이동에서 약 2.64MB 압축 전송과 2.86~4.10초 대기를 관찰했다. 이것이 이번 변경의 직접 근거이다.

`protected/(analysis)/layout.tsx`에 iframe 하나를 두어 A·B·C·D 사이에서 유지한다. URL은 그대로이며 각 페이지의 `requireSession()`도 유지한다. 메뉴 변경은 같은 문서의 허용된 해시로 이동한다. 보고서 내부의 다른 분석 메뉴는 동일 출처 `postMessage`와 Next Router로 연결한다. 메시지 origin·source와 기존 앵커 허용 목록을 모두 검사하며 임의 URL은 허용하지 않는다. iframe 해시 동기화는 `location.replace`로 불필요한 하위 이력을 추가하지 않는다.

경영진·계정·관리자 등 분석 그룹 밖으로 나가면 iframe은 해제된다. 로그아웃 뒤 새 문서를 얻으려면 기존 서버 인증을 다시 통과해야 한다. HTTP 응답의 `private, no-store`, CSP, X-Frame-Options, Supabase 인증·RLS·역할 검사는 변경하지 않았다. 계정별 데이터를 전역 캐시에 저장하지 않으며 사전 데이터 조회도 추가하지 않았다.

이 변경은 브라우저에서 이미 열린 문서를 재사용하는 것이다. 운영 HTTP 캐시 정책이나 DB 구조를 바꾸지 않는다. 통합 보고서에서는 **이동 연결 스크립트만** 변경했다. 그 부분을 제외한 모든 HTML·CSS·계산·차트 코드·연구 JSON·PDF가 원본과 바이트 단위로 동일하다. 확인되지 않은 React 병목을 이유로 일괄 memoization을 추가하거나 데이터 기간을 축소하지 않았다.

## 3. 동일 환경의 성능 재측정

Node 24.19.0, Chrome 158.0.8127.108, Playwright 1.65.2, 1600×900, 네트워크 제한 없는 loopback에서 동일 lockfile의 **프로덕션 빌드** 두 개를 별도 포트로 실행했다. 인증은 앱 코드를 우회하지 않는 로컬 Supabase Auth 프로토콜 fixture를 사용했다. 메인 외부 시장 API는 동일한 고정 오류 응답으로 격리했다. 이 값은 운영 Supabase·외부 API 지연을 포함하지 않는다.

각 순회는 메인→A→B→C→D→A이며 10회 반복했다. 매 순회 분석 그룹을 떠나 문서를 해제한 뒤 재진입했다. 따라서 첫 보고서 진입과 그룹 안 문서 재사용을 구별할 수 있다. 브라우저 HTTP 캐시는 유지했고 보고서는 양쪽 모두 no-store였다. 첫 순회와 이후 warm 정적 자원 순회는 원시 기록의 repeat로 구분한다. 완전히 빈 브라우저 캐시 10회 비교나 네트워크 제한 환경의 개선율은 검증하지 않았다.

측정 종료는 문서 load, 활성 분석 섹션, C의 canvas 존재, 두 animation frame, CSS 애니메이션 종료와 보이는 canvas에서 계측 대상 Canvas2D 메서드 호출의 100ms 정지를 이용한 **근사 준비 시점**이다. 모든 차트·지연 렌더 완료를 보장하지 않는다. 애니메이션 설정 자체는 바꾸지 않았다. 중앙값은 10개 중 가운데 두 값의 평균, p90은 nearest-rank(정렬 9번째)이며 p95는 보고하지 않는다.

| 시나리오 | 전 중앙값(ms) | 후 중앙값(ms) | 전/후 p90(ms) | 단축률 | 상태 |
|---|---:|---:|---:|---:|---|
| 메인→A | 853.4 | 850.3 | 869.1 / 868.1 | 0.4% | PASS, 유의한 개선 주장 없음 |
| A→B | 499.2 | 149.6 | 571.4 / 177.3 | 70.0% | PASS |
| B→C | 732.0 | 425.5 | 767.7 / 442.7 | 41.9% | PASS |
| C→D | 446.0 | 142.4 | 485.6 / 161.0 | 68.1% | PASS |
| D→A 재방문 | 865.6 | 719.9 | 869.3 / 723.6 | 16.8% | PASS, 30% 목표 미달 |

단축률 = (전−후)/전×100. 최초 순회의 메인→A는 전 1,122.6ms, 후 1,324.9ms로 각각 n=1인 관찰값이다. 초기 탐색에서 애니메이션 종료 전 측정한 더 큰 개선율은 최종 결과로 사용하지 않았다. 반복 전환의 문서 요청은 50→10회이며, 보고서 압축 본문 전송량은 129,086,500→25,814,800바이트이다. 일반 API·RSC·정적 자원 전체 요청이 80% 줄었다는 의미가 아니다. 그룹 안 재이동에서 보고서 요청이 0회가 되며 다른 화면을 거쳐 다시 들어오면 재인증·새 문서 전송이 발생한다.

전체 Next 정적 JS 청크는 전 19개/1,498,591바이트, 후 20개/1,500,436바이트(gzip 합계 446,352→447,457바이트)로 소폭 증가했다. 이것은 최초 페이지의 다운로드 크기가 아니라 모든 청크의 합이다. 최초 JS 번들 축소나 첫 진입 개선은 이번 성과로 주장하지 않는다. 보고서의 12.5MB 첫 전송·파싱과 C 최초 초기화 비용은 남는다.

## 4. 별도로 측정한 운영 기준선

사용자 승인 계정으로 정상 이용 수준에서 측정하고 로그아웃했다. 계정·쿠키·키는 증빙에 포함하지 않았다. 운영 문서 크기는 12,513,503바이트로 비교용 main 파일과 다르므로 **운영값과 로컬값의 비율을 개선율로 계산하지 않는다.**

- 비로그인 첫 화면 1회: FCP/LCP 2,404ms, CLS 0. 같은 문맥의 warm 새로고침 2회: FCP 432/364ms, LCP 432/380ms, CLS 0. 단일 cold 표본에서 분포를 추정하지 않았다.
- 별도 로그인 측정 1회: 경영진 URL 1,850.7ms, 3개 초기 조회가 완료되고 사용 가능한 차트 표시 4,359.2ms. 당시 환율 과거 자료 추가 조회가 진행 중이었다. 전체 과거 자료 완료 시간과 구분한다.
- 실제 분석 전환 9회에서 2,857~4,104ms, 압축 문서 약 2.64MB가 반복 전달됐다. 추가 1회 동일 A 메뉴 클릭(87.7ms)은 실제 화면 전환 표본에서 제외한다. 이 운영 검사는 차트 존재·두 frame 기준이며 로컬의 애니메이션 안정 기준과 직접 비교하지 않는다.

FCP/LCP/CLS는 Playwright PerformanceObserver의 실험실 관찰값이다. 현장 INP·실제 사용자 통계가 아니다. navigation/resource timing과 Long Task는 원시 기록에 보관했다. Lighthouse TBT, React Profiler 렌더 횟수, 독립 JS CPU 실행시간, 운영 API 서버 내부 처리시간은 NOT_TESTED이다. 승인된 사용자 계정으로 Supabase 관리자 실행계획을 조회할 권한이 생기는 것은 아니므로 EXPLAIN·인덱스 효과·RLS 비용 검증은 BLOCKED이다.

## 5. 기능·디자인·데이터 검증

표시된 A·B·C·D 텍스트, 내장 JSON, PDF 해시와 각 영역 SVG/canvas 수를 비교했다. 원본 차트 수는 A SVG 1, B SVG 12, C SVG 15/canvas 10, D 0이며 이는 숨겨진 하위 패널을 포함한 DOM 수이지 전부 동시에 보이는 차트 수가 아니다. 연구 수치를 재계산·재해석하거나 PR #3의 연구판을 이식하지 않았다.

Chrome·Edge의 1920×1080, 1600×900, 1366×768에서 A·B·C·D 스크린샷을 보관했다. 메뉴·내부 이동·뒤로/앞으로·실제 섹션 앵커·새로고침/직접 링크·빠른 연속 이동·메인의 기간/지수 선택·CSV·오류 복구·시뮬레이션·설정 화면 진입과 iframe 해제·권한 격리·로그아웃을 실행했다. C는 세 하위 화면의 차트 존재를 검사했으며 C 선택기 조작은 52개 PASS에 포함되지 않는다. D의 share 50%, margin 2%p 입력 시 기존 공식 결과 +77.75억원을 확인했다. 분석 그룹 재방문 시 입력이 유지된다.

GC 후 양 브라우저 모두 5회 순회에는 문서 6개·DOM 11,586개, 10·15회에는 문서 3개·DOM 11,574개였다. 이벤트 리스너 1,412개는 모든 표본에서 일정했다. 이 길이에서 누적 증가가 관찰되지 않았다는 뜻이며 장기 메모리 누수 부재를 보증하지 않는다. 브라우저별 세부 검사 결과와 최종 개수는 `evidence.json`을 기준으로 한다. 기존 인증 단위 테스트 4개와 앵커·이동 검증 2개, ESLint, 프로덕션 빌드의 타입 검사를 실행했다.

실제 관리자 회원 조회·변경과 RLS 운영 정책, 시장기관 API 장기 장애/전체 과거 자료 완료, C의 모든 개별 모델·필터 조합·내보내기·툴팁 전체, 실제 연구 재학습은 실행 범위 밖이다. 해당 코드와 자료는 그대로 유지했다. 원본을 보존한 것과 모든 가능한 동작을 독립적으로 재검증한 것은 구분한다.

## 6. 독립 검수

Research Editor(Codex)는 지정 문서·증빙·측정 스크립트를 읽기 전용으로 검토하고 100개 표본의 중앙값·p90을 재계산해 일치를 확인했다. 필수 P2인 메모리 표본 설명과 근사 준비 기준의 한계 문구를 수정했고, 설정 화면·C 선택기 검증 범위도 구체화했다. 커밋 `123cecd` 재검토에서 두 필수 P2의 해소와 새로운 P0/P1/필수 P2가 없음을 확인했다. 테스트 재실행·운영 접근·Vera 코드 QA를 대신한 검토는 아니다. Vera(Claude) 코드 QA는 대기 중이다. 검수자에게는 공개 코드와 계정 정보가 제거된 측정 증빙만 전달했다.

## 7. GitHub 반영과 남는 승인

기존 PR #2·#3과 다른 팀원 브랜치를 수정하지 않았다. 별도 clone의 전용 브랜치에서 작업했으며 main 병합·운영 DB 변경·운영 재배포는 하지 않았다. 기준 main의 Vercel 성공 상태가 확인되므로 브랜치 push가 Preview를 자동 생성할 가능성이 있다. Vercel 관리자 설정에서 Preview 공개 범위와 환경변수/운영 자원 연결을 확인하지 못했다. 원격 push와 PR 생성은 이 확인 또는 해당 Preview 위험을 포함한 사용자 승인 전까지 보류한다. PR 본문은 같은 폴더의 `PR_BODY.ko.md`에 준비한다.

현재 상태: **READY_WITH_LIMITATIONS (Editor 재검토 완료, Vera 코드 QA 대기, 원격 게시 대기)**. 운영 성능 개선 완료가 아니다. 병합·배포 후 동일 조건의 운영 재측정이 필요하다. 롤백은 이 성능 개선 PR의 변경만 revert하면 되며 DB 롤백은 필요 없다.

## 8. 재현 명령과 증빙

저장소 루트에서 실행한다. 실제 운영 계정 대신 로컬 fixture를 사용하며 모든 서버는 127.0.0.1에만 바인딩한다. `.performance/`는 Git에서 제외되어 있다.

```powershell
npm.cmd install --prefix .performance/tools --no-audit --no-fund playwright@1.65.2
New-Item -ItemType Directory -Force .performance/baseline
git archive 6f82d78a97b309b703daf6bf222554106e2ea14f -o .performance/baseline.tar
tar -xf .performance/baseline.tar -C .performance/baseline
npm.cmd --prefix web ci --no-audit --no-fund
npm.cmd --prefix .performance/baseline/web ci --no-audit --no-fund
node web/scripts/performance/auth-fixture.mjs
```

다른 터미널들에서 다음 환경변수를 동일하게 설정하고, 각각 web과 `.performance/baseline/web`에서 `npm.cmd run build`를 실행한 뒤 `npm.cmd run start -- --hostname 127.0.0.1 --port 4321`(개선본), `--port 4320`(기준선)을 실행한다. 로컬 환경변수는 커밋하거나 Vercel 설정에 넣지 않는다.

```powershell
$env:NEXT_PUBLIC_SUPABASE_URL='http://127.0.0.1:4319'
$env:NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY='local-fixture-public-key'
```

```powershell
node web/scripts/performance/benchmark.mjs
node web/scripts/performance/regression.mjs
npm.cmd --prefix web run test:auth
node --experimental-strip-types --test web/scripts/report-navigation.test.mjs
npm.cmd --prefix web run lint
```

Chrome/Edge가 설치되어 있어야 한다. 운영 계정·Supabase 관리자 키·운영 원자료는 재현에 필요하지 않다. `evidence.json`에는 최종 반복 표본, 원본 보존 해시, 회귀 결과, 별도의 운영 관찰값을 통합했다. 큰 화면 이미지와 빌드 로그는 로컬 `.performance/`에 보관한다. 승인 없는 추가 외부 공개나 비용을 발생시키지 않는다.
