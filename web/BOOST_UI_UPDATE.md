# BOOST UI 적용 가이드

## 적용 방법
1. 기존 company-dashboard 폴더를 백업합니다.
2. 이 ZIP을 압축 해제하고 내부 app, components, features, public 폴더를 기존 company-dashboard의 동일한 위치에 **병합**합니다. 기존 폴더 전체를 삭제하거나 교체하지 마세요. 같은 이름의 파일만 덮어씁니다.
3. 기존 `.env.local`, Supabase 설정, node_modules와 데이터는 그대로 유지합니다.
4. 기존 터미널에서 Control+C로 서버를 종료한 뒤 `npm run dev`를 실행합니다.

public/login/user.webp와 public/login/admin.webp는 반드시 package.json과 같은 프로젝트 루트에 있는 public 아래에 배치합니다.

## 변경 사항
- 경영진 대시보드: 코랄 그라데이션 소개 영역, 물류 일러스트, 네이비 타이포그래피, 카드 스타일.
- 보호된 페이지 공통 레이아웃: 기존 사이드 메뉴를 반응형 상단 메뉴로 재배치, BOOST 로고, 설정·관리자·로그아웃 및 기존 테마 전환 유지.
- A/B/C/D: 최신 B 레이아웃 수정본 report.html에 디자인 전용 CSS 블록 한 개만 추가. 원래 HTML, 차트, 내장 데이터, JavaScript는 변경하지 않음.
- 사용자/관리자 로그인과 회원가입, 가입 완료 화면: 기존 로그인과 일관된 코랄/블루 계열 디자인 및 원본 3D 일러스트 사용.
- 참조 이미지의 랜딩 페이지는 별도로 만들지 않고 기존 경영진 화면과 보고서에 디자인 시스템만 반영. 실제 데이터에 없는 지표는 추가하지 않음.

## 확인 주소
- /auth/login — 사용자 로그인
- /auth/admin — 관리자 로그인
- /auth/sign-up — 사용자 회원가입 (기존 Supabase 모드 필요)
- /auth/admin/sign-up — 관리자 회원가입 (기존 관리자 가입 설정 필요)
- /protected/executive — 경영진 대시보드
- /protected/a, /protected/b, /protected/c, /protected/d — 보고서

## 검증 범위
- 원본 통합 프로젝트의 lib/ 및 app/api/ 파일 동일함 확인.
- report.html의 신규 CSS 블록을 제거하면 직전 report.html과 정확히 일치함 확인.
- TS/TSX 72개 소스 파일 구문 검사: 오류 0개. 전체 TypeScript 타입 검사와 Next.js 빌드는 미실행.
- 기존 인증 단위 테스트 4개 통과.
- 실행 환경의 브라우저 접근 제한으로 실제 화면 렌더링/실제 Supabase 로그인/회원가입은 검증하지 못함.
- 원본 참조 일러스트는 이전에 제공한 사용자/관리자용 이미지 재사용. 참고 랜딩 페이지와 픽셀 단위 동일 구현은 아님.
