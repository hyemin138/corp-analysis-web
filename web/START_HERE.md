# BOOST 전체 통합 프로젝트 — 실행 방법

이 폴더는 기존 프로젝트와 최신 BOOST UI를 합친 전체 소스입니다. 별도 덮어쓰기가 필요하지 않습니다.

1. 압축을 푼 `BOOST-company-dashboard` 폴더를 VS Code의 File > Open Folder로 엽니다. `package.json`이 있는 폴더가 프로젝트 루트입니다.
2. 이전 프로젝트의 `.env.local` 파일을 이 폴더에 복사합니다. API 키와 관리자 등록 코드 등 비밀정보는 ZIP에 넣지 않았습니다. 기존 Supabase 프로젝트와 테이블은 그대로 사용합니다.
3. 기존 개발 서버를 Control+C로 종료합니다. 터미널에서 `pwd`로 새 프로젝트 루트를 확인합니다. Node.js 22 LTS 권장 (Next.js 최소 20.9).
4. 다음 명령을 실행합니다.

```bash
npm ci
npm run dev -- --port 3002
```

5. 터미널에 표시된 주소, 기본적으로 http://127.0.0.1:3002/auth/login 으로 접속합니다. 3002번 포트를 지정하는 이유는 이전 프로젝트가 3000번에서 실행 중일 때 혼동을 막기 위해서입니다.

## 화면
- /auth/login : 사용자 로그인
- /auth/admin : 관리자 로그인
- /auth/sign-up : 사용자 회원가입 (Supabase 환경변수 필요)
- /auth/admin/sign-up : 관리자 회원가입 (기존 관리자 등록 환경변수 필요)
- /protected/executive : 경영진
- /protected/a, /protected/b, /protected/c, /protected/d : ABCD
- /protected/admin : 회원 관리 (관리자 권한 필요)

## 검증 및 변경 범위
- 기존 인증 로직(lib/), 시장 데이터 및 보고서 API(app/api/) 원본 일치 확인.
- 직전 report.html에 추가된 BOOST CSS를 제외하면 원본과 바이트 단위로 동일합니다. 기존 분석 결과와 차트 스크립트를 변경하지 않았습니다. ABCD는 기존과 동일하게 HTML 스냅샷을 사용합니다.
- 사용자·관리자 일러스트 파일을 프로젝트 루트의 public/login에 포함했습니다.
- 기존 회원관리 페이지에서 실제 파일명과 다른 member-actions import를 member_action으로 수정했습니다.
- 전체 TypeScript 검사 통과 및 인증 단위 테스트 4개 통과(기존 ZIP의 의존성을 사용한 로컬 검사).
- 실제 Supabase 접속 및 Next.js 브라우저 렌더링/전체 빌드는 검증하지 못했습니다. 실제 로그인과 회원가입은 기존 환경 설정이 필요합니다.
- node_modules, .next, .env.local은 제외했습니다. npm ci로 의존성을 설치하세요.

이전에 작성한 BOOST_UI_UPDATE.md는 부분 업데이트 방식의 기록입니다. 이번 전체 프로젝트에는 START_HERE.md의 방법만 따르면 됩니다.
