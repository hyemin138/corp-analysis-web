# 성능 최적화 PR 게시 — 2026-12-10

기존 최적화 완료 코드 7041e65와 1차 체크포인트 bb0eb3b를 재사용한다.
이번에는 최적화 재개발이나 측정 재수집을 하지 않았다. 7041e65 이후 web 구현 변경은 없고,
이번 제출에 필요한 브랜치 한정 배포 차단 설정과 문서만 추가한다.

## 범위와 최신 main

- base: main 6f82d78a97b309b703daf6bf222554106e2ea14f (2026-12-10 fetch).
- head: feat/web-initial-load-optimization. 7041e65·bb0eb3b가 모두 조상으로 보존됨.
- base가 이미 head의 조상이므로 팀원 최신 변경과 충돌/추가 병합 없음.
- 별도 성능 PR 하나를 Ready for review로 제출한다. C파트 PR #3은 변경하지 않는다.
- main 병합, 운영 재배포, Vercel 프로젝트/운영 Supabase 설정 변경은 수행하지 않는다.

## Preview 자동 배포 차단

Vercel 공식 git.deploymentEnabled의 브랜치별 제외 기능을 사용한다.
vercel.json과 web/vercel.json은 다음과 같은 **동일한 단일 규칙**만 담는다.

```json
{ "git": { "deploymentEnabled": { "feat/web-initial-load-optimization": false } } }
```

현재 저장소에는 기존 Vercel 설정 파일이 없고 실행 앱의 package.json은 web/에 있다.
저장소 루트 또는 web/를 프로젝트 루트로 읽는 경우를 모두 방어하기 위해 두 위치에 둔다.
두 파일은 배포 명령·환경변수·인증·도메인·Production 설정을 정의하지 않는다.
main과 다른 브랜치는 규칙에 없으므로 Vercel 기본 동작을 유지한다.
설정을 포함한 커밋을 **첫 push에 함께** 올려 먼저 공개 Preview를 만드는 절차를 피한다.
커밋 메시지의 skip 문자열이나 빌드 취소만을 차단 근거로 사용하지 않는다.

공식 근거: https://vercel.com/docs/project-configuration/git-configuration
프로젝트 루트 규칙: https://vercel.com/docs/project-configuration/project-settings
정책 적용 뒤 GitHub의 커밋 상태·체크·PR 댓글을 확인해 새 배포 링크가 생기는지 점검한다.
프로젝트 관리자 설정 화면을 직접 검증했다는 뜻은 아니다.

## 데이터 및 비밀 검증

새 연구 데이터 파일·PDF·ZIP·실제 환경파일·인증정보를 추가하지 않는다.
기존 main은 report.html에 전체 연구 JSON과 PDF를 이미 포함하고 있다.
이번 PR은 그 파일의 이동 통신 브리지만 수정했고, 본문의 연구 JSON·A/B/C/D 코드·PDF payload는
main과 같다(다중 행 코드 비교는 Windows CRLF를 LF로 정규화). 연구 수치·모델은 변경하지 않았다.
이 진술은 저장소 전체에 데이터가 없다는 의미나 재배포 권한 인증이 아니다.
새 성능 JSON 증빙은 기존 측정·회귀 기록이며 원 연구 관측자료 추가본이 아니다.
.env/.vercel, 로컬 계정·로그·캡처·측정 서버·의존성은 커밋하지 않는다.

## 관리자 확인이 필요한 경우

브랜치 차단과 달리 실제 Preview를 만들려면 관리자가 먼저 확인해야 한다.
Deployment Protection에서 Preview Vercel Authentication 적용·비인증 접근 차단을 확인하고,
Shareable Link/Trusted Sources/bypass 범위를 검토한다. Preview 환경변수는 Production과 분리하고
운영 Supabase/서비스 키·운영 API 자원을 연결하지 않는다. 비밀 값 자체는 전달하지 않는다.
필요 시 Settings → Build and Deployment → Ignored Build Step → Only build production을
관리자 검토하에 선택할 수 있으나, 이는 다른 Preview에도 영향을 주므로 이번 작업에서 변경하지 않았다.
세부 요청문은 ADMIN_REVIEW_REQUEST.ko.md를 재사용한다. 관리자 확인을 받았다고 기록하지 않는다.

## 검증과 게시 기록

7041e65의 기존 측정 수치·독립 QA는 REPORT.ko.md와 두 원시 증빙 JSON에 그대로 보존한다.
이번 재실행은 동일 main/코드의 기능 회귀와 빌드 호환성을 확인하는 것이며 새 성능 측정은 아니다.
최종 재실행·원격 상태는 PR 본문의 2026-12-10 항목을 따른다.

2026-12-10 제출 전 재실행: lint·production build/TypeScript·단위9개 통과. Chrome/Edge 기존 회귀82+최초 진입26+차트 실패4+C 스트림8=120개 통과, 페이지 오류0. 연구 payload와 본래 측정 증빙은 변경 없음. 원본 작업 공간 HEAD fa5310d와 미커밋 상태도 보존한다.
