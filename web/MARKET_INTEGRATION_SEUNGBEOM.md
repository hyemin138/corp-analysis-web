# 김승범 작업 내역 · 환율·국제유가·해상운임 대시보드

로그인 후 `/protected`에서 EIA의 WTI·브렌트유 일별 현물가격, 한국수출입은행의 최신 원/달러 매매기준율과 일별 환율 추이를 확인할 수 있습니다. 환율 단위는 1달러당 원화(KRW/USD)입니다.

부산발 해상운임 패널에서는 한국해양진흥공사의 KCCI 종합지수(pt)와 미주 서안·미주 동안·유럽 주간 운임(USD/FEU)을 확인할 수 있습니다. FEU는 40피트 컨테이너 1개를 뜻합니다. 차트에서 종합지수와 항로 운임을 선택해 단위별로 확인할 수 있습니다.

## 새로 추가한 파일

| 파일 | 담당 기능 |
| --- | --- |
| `app/api/market/exchange-rates/route.ts` | `GET /api/market/exchange-rates`에서 환율 조회 결과 반환 |
| `app/api/market/freight/route.ts` | `GET /api/market/freight`에서 KCCI 종합 및 항로별 운임 반환 |
| `lib/market-data/freight.ts` | 한국해양진흥공사 공식 시계열 표에서 요청일 기준 약 1년의 주간 운임 조회 |
| `lib/market-data/kcci-snapshot.json` | 조회가 불가능할 때 사용할 공식 공표자료 사본 (최신 기준일 2026-11-23) |
| `app/api/market/oil/route.ts` | `GET /api/market/oil`에서 국제유가 조회 결과 반환 |
| `lib/market-data/exchange-rates.ts` | 한국수출입은행 최신 고시값과 최근 1년 추이 제공. 날짜별 조회를 나눠 처리하고 조회 결과는 서버 메모리에 재사용 |
| `lib/market-data/korea-exim.ts` | 한국 날짜 기준 일별 USD 매매기준율 조회 및 API 오류 처리 |
| `lib/market-data/oil.ts` | EIA에서 WTI·브렌트유를 불러와 유종별 시계열로 변환. API 실패 시 EIA 공식 일별 현물가격 표에서 조회 |
| `lib/market-data/server.ts` | 공통 응답 생성, 오류 처리 및 완료된 응답의 서버 캐시 적용 (유가 15분, 환율 5분, 해상운임 60분) |
| `lib/market-data/types.ts` | 관측값, 시계열, API 응답의 공통 타입 정의 |
| `features/dashboard/market-dashboard.tsx` | 패널별 최초 조회, 수동 새로고침, 30분 간격 재조회 및 화면 배치 |
| `components/dashboard/market-panel.tsx` | 최신 관측값 카드, 변동률, 조회 기간 선택, 관측값 표, CSV 다운로드, 로딩·오류 안내 |
| `components/dashboard/market-chart.tsx` | Recharts 기반 기간별 시계열 차트 |

세 API는 `success`, `data`, `source`, `fetchedAt`, `error`를 반환합니다. 정상 응답의 `data.series`에는 지표별 단위와 날짜별 관측값이 들어갑니다. 화면의 관측일은 원자료 기준일이고, `fetchedAt`은 서버가 자료를 수집한 시각입니다.

## 연결을 위해 수정한 기존 파일

| 파일 | 수정 내용 |
| --- | --- |
| `app/protected/page.tsx` | 기존 Supabase 세션 확인과 로그인 이동을 사용해 로그인 후 `MarketDashboard`를 표시 |
| `app/protected/layout.tsx` | 대시보드가 화면 폭을 사용할 수 있도록 본문 영역 클래스 조정 |
| `.env.example` | 서버에서 사용하는 `EIA_API_KEY`, `KOREA_EXIM_API_KEY` 항목 추가 |
| `package.json`, `package-lock.json` | 차트 의존성 `recharts` 추가 |
| `tailwind.config.ts` | `features/`를 Tailwind 탐색 경로에 추가하고 애니메이션 플러그인을 import로 불러옴 |
| `eslint.config.mjs` | Next.js 생성 파일을 린트 검사 경로에서 제외 |

예진님 쪽 작업과 접점은 `app/protected/page.tsx`의 로그인 확인 뒤 `MarketDashboard`를 렌더링하는 부분입니다. 현재 진입 조건은 Supabase 로그인 세션이며, 사용자·관리자 등급별 접근 제어는 원본 역할 분담에 따라 예진님 담당입니다.

## 로컬에서 확인하기

Node.js 22 이상에서 프로젝트 폴더를 엽니다. 기존 `.env.local`을 쓰는 경우 Supabase 설정을 그대로 사용하고 `EIA_API_KEY`를 추가합니다. 새로 실행하는 환경이라면 `.env.example`을 `.env.local`로 복사한 뒤 팀 Supabase URL·publishable key와 발급받은 EIA 키를 채웁니다. 한국수출입은행 [환율 정보 API](https://www.data.go.kr/data/3068846/openapi.do)에서 발급받은 인증키를 같은 파일에 `KOREA_EXIM_API_KEY=발급받은_키`로 추가합니다. 저장 후 개발 서버를 다시 실행합니다.

한국수출입은행은 영업일 오전 11시 전후에 환율을 갱신합니다. 최신 카드에는 조회에 성공한 가장 최근 고시 기준일을 표시합니다. 최신 카드와 추이 차트 및 CSV에는 모두 한국수출입은행의 동일한 매매기준율을 사용합니다. 처음 열거나 서버를 다시 시작하면 최신 값부터 표시하고 최대 1년의 이전 데이터를 차례로 채웁니다. 조회에 실패하면 안내를 표시하며 새로고침으로 조회를 재시도할 수 있습니다.

```powershell
npm ci
npm run dev
```

[로컬 대시보드](http://localhost:3000/protected)에 접속해 로그인한 뒤 국제유가·환율·해상운임 카드와 기간 선택, 차트, CSV 다운로드를 확인합니다. `npm run lint`와 `npm run build`로 코드와 빌드를 확인할 수 있습니다.

KCCI는 별도 API 키가 필요 없습니다. [KOBC 공식 주간 시계열](https://kobc.or.kr/ebz/shippinginfo/timeseries/gridList.do?mId=0304000000)을 조회합니다. 공식 페이지 갱신에 실패하면 마지막으로 확보한 자료의 기준일을 함께 표시합니다.

유가 API 조회가 실패하는 경우 미국 에너지정보청의 공개 일별 현물가격 표를 사용하며, 어느 방식으로 조회했는지 유가 패널에 안내합니다.
