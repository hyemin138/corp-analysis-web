# 교차분석 · 검토 메뉴 통합 — 2026-11-30

## 구현과 사용자 이동

기준은 `feat/c-market-dashboard`의 `baf05fd05a8ea39b8625cf6ce50ff48a88db2be7`입니다. 기존 CrossReview를 다시 구현하지 않고 다섯 번째 **교차분석 · 검토** 메뉴에서 렌더링합니다.

- 기존 네 화면 → 다섯 번째 메뉴로 직접 이동합니다.
- **예측 신뢰도 → 교차분석 · 검토 열기 → C 시장 변화로 돌아가기**로 연결됩니다.
- 분기 비교 / 월별 비교 / 연간·정의 / 결론 구성안 탭과 기존 지표 선택·차트를 유지합니다.
- 주 메뉴는 새로고침 후에도 선택 상태를 복원합니다. 시장의 날짜·기간·선택값은 교차분석을 방문했다 돌아와도 유지합니다.
- 교차분석 내부 탭·비교 지표는 별도 로컬 상태입니다. 다른 주 메뉴를 방문한 후 재진입하면 분기 비교·KCCI 기본값으로 시작합니다. **교차 필터 초기화**도 같은 기본값으로 되돌립니다.

검토 내용은 **검토 시안 · 팀 승인 전**입니다. 연구 `CONDITIONAL_REVIEW`, 전체 프로젝트 최종 배치·담당·공통 결론의 팀 결정 미완료 상태를 유지합니다. 이번 사용자 지시는 C 모듈 내부 메뉴 연결을 허용한 것이며 연구 결론 승인으로 간주하지 않습니다.

## 재사용 및 구조

|파일|변경|
|---|---|
|`src/App.tsx`|다섯 번째 메뉴·active 표시·CrossReview 렌더링·시장 복귀·예측 진입 연결|
|`src/state.ts`|`View`에 cross 추가, 저장된 화면 allowlist 확장|
|`src/components/ResearchStory.tsx`|실제 교차분석 진입 콜백과 버튼|
|`src/cross/CrossReview.tsx`|embedded/onBack props, 단독 main/내부 section, 내부 h2, import 안내·재시도·복귀·교차 필터 초기화|
|`src/cross/cross-review.css`|embedded 여백·제목·독립 footer, import 명령 줄바꿈, 작은 데스크톱 높이에서 다섯 메뉴 간격|
|`tests/browser/cross-menu.spec.ts`|신규 7개 Chrome 테스트|
|`tests/browser/story.spec.ts`, `tests/browser/v2.spec.ts`|기존 네 화면 회귀를 유지하고 주 메뉴 5개·실제 CTA 기대값만 갱신|

앱 내부는 최상위 main 한 개·h1 한 개이며, standalone `cross-review.html`에서는 기존 main/h1 진입점을 유지합니다. 교차분석 전용 초기화를 제공하므로 시장 전역 초기화와 주간 스냅샷 띠는 교차 화면에 중복 노출하지 않습니다. 주간 관측일이 분기·월별 자료의 기준기간처럼 보이지 않게 합니다.

`CrossAnalysisProvider`와 `MarketDataProvider`는 기존대로 분리되어 있습니다. 계산·통계·데이터 의미를 바꾸지 않았습니다. `src/cross/analysis.ts`, `provider.ts`, `CrossTables.tsx`, `CrossEvidence.tsx`, 기존 네 `src/pages`, `src/domain.ts`, `src/analysis.ts`는 기준 커밋과 동일합니다. A·B·DB·전처리 파일은 변경하지 않았습니다.

## 교차자료가 없는 경우

공개 Git에는 내부 연구 JSON을 추가하지 않습니다. C 자료가 있는 상태에서 교차자료가 없으면 import 명령·오류 사유·재시도·시장 복귀를 표시합니다. 로딩 실패가 기존 네 화면을 막지 않습니다.

`web/c-market`에서 아래 경로를 실제 팀 인계본 폴더로 바꿔 실행합니다.

```powershell
py -3.13 -B scripts/import_cross_analysis.py --team-data "C:/team-data/TAEWOONG_TEAM_DATA_FINAL"
```

이후 화면의 **교차자료 다시 불러오기**를 누릅니다. 교차자료 공급·검증 정책 자체는 이번 변경에서 재설계하지 않았습니다.

## 실제 검증

|검사|결과·범위|
|---|---|
|`npm.cmd test`|19/19 PASS: 기존 계산·모듈 검사|
|`npm.cmd run test:data`|33/33 PASS: 실제 로컬 자료 기반 검사|
|`npm.cmd run build`|TypeScript·Vite production build PASS|
|`QA_RUN_TAG=cross-menu npm.cmd run test:browser`|설치된 Google Chrome, 39/39 PASS, skipped/flaky/unexpected 모두 0|
|추가 production Chrome smoke|4174에서 다섯 메뉴·교차 네 탭·실제 canvas·예측 진입·시장 복귀·main 1개, pageerror/console error 0|
|해상도|1920×1080 / 1600×900 / 1366×768, 교차 네 탭의 가로 넘침·다섯 메뉴와 하단 안내 겹침 검사 통과|

39개는 기존 32개 회귀에 신규 7개를 추가한 수입니다. 실제 지표 선택, Holm 표시의 저장 데이터 일치, 초기화, 월별 8상관·연간 6행·H-X1, 새로고침, 오류 import/재시도, 시장 날짜 보존을 검사했습니다. 기존 네 분석 화면의 실제 차트·필터·커서·내보내기·화면 전환 검사는 기존 suite를 재실행했습니다.

새 캡처 15장과 production 캡처 1장은 로컬 `qa/cross-menu/screenshots/`에 있습니다. 작성자는 1920·1366 메뉴 viewport와 1600 월별 전체 화면 및 production 메뉴 캡처를 직접 열어 정보 배치·메뉴 가시성·잘림 여부를 확인했습니다. 모든 캡처의 전 픽셀을 수동 전수 검수한 것은 아닙니다. 자동 로그는 `qa/browser-cross-menu.json`, `qa/cross-menu/production-smoke.json`입니다. QA 캡처·내부 자료·빌드는 공개 Git에 포함하지 않습니다.

기존 Claude 독립 검수는 변경 없는 계산·자료에 대한 이전 판본 근거로만 재사용합니다. 이번 메뉴 통합을 Claude가 새로 독립 검수했다고 표시하지 않습니다. 연구적 한계 및 팀 미승인 상태는 유지하며 접근성 전수·모바일 검사는 이번 범위가 아닙니다.

## 입력 무변경 근거

|로컬 파일|SHA-256 (기준과 일치)|
|---|---|
|`public/data/market.json`|`e81a5ddf8f6d48c36d405302771f694d82abd3a77e94928c516d6128e81368f3`|
|`public/data/cross-analysis.json`|`6f51816c5926bd7bce0330500b770b7f068e367da431123de56e405e690af22b`|

## 실행과 Git 범위

현재 실행 확인 주소는 **http://127.0.0.1:4174/** 입니다. 왼쪽 다섯 번째 메뉴를 선택합니다. 기존 별도 `/cross-review.html`도 유지합니다.

새 개발 세션은 Node 의존성과 내부 데이터를 준비한 뒤 `npm.cmd run dev`로 5174에서 실행합니다. 프로덕션은 `npm.cmd run build` 후 `npm.cmd run preview`로 4174에서 실행합니다. 이미 켜진 4174 서버가 있으면 중복 실행하지 않습니다.

기존 [Draft PR #2](https://github.com/hyemin138/corp-analysis-web/pull/2)를 같은 feature 브랜치에서 갱신합니다. main 직접 push·병합·배포와 다른 팀 작업 폴더 변경은 수행하지 않습니다. 이전 독립 ZIP은 덮어쓰지 않습니다. 결론 화면 별도 작업자는 이 변경을 확정 커밋 기준으로 확인한 뒤 충돌 없이 연결해야 합니다.
