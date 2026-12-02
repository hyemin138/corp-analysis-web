# A·C 연구 코드 인계

## 사용 순서

GitHub의 `research/README.md`부터 읽고 원자료 담당자에게 입력 계약의 비공개 스냅샷을 요청한다. A와 C를 독립 실행할 수 있으며 웹 앱·인증·DB는 필요 없다. 필요한 원문·채택 판본·설계 잠금이 없으면 해당 단계는 입력 대기다. 자료를 GitHub에 추가하지 않는다.

## 브랜치·변경 범위

- 저장소: `hyemin138/corp-analysis-web`.
- main 기준 SHA: `d166d2d7ee5866d83b613194e78a97f3457d521f` (2026-12-02 KST 재확인).
- 새 브랜치: `feat/research-a-c-reproducibility`.
- 새 clone 폴더명: `corp-analysis-web-research` (캡스톤 루트 하위).
- 변경은 `research/`, `.gitignore`, `.gitattributes`, `.env.example`뿐. LF를 고정해 Windows checkout에서도 이관 해시가 유지된다. 기존 README·웹·DB·preprocessing·analysis 파일과 PR #2는 유지했다.
- 공개할 내용은 A 전처리/분해/비교/CFO, C 운임·통항/고정 상태/EUMED 예측·평가, 실행환경·테스트·문서다. 데이터·대시보드·B·ABC/BC 코드는 없다.

커밋은 A, C 전처리·상태, C 예측·평가, 환경·검산·문서를 구분한다. 원본/이관 SHA와 선별 함수는 SOURCE_CODE_MANIFEST, 전체 후보는 RESEARCH_CODE_INVENTORY, 제외 이유는 RESEARCH_CODE_SELECTION을 따른다.

## 검증과 남은 조건

작성자가 실제 입력으로 A 252셀·110×73 패널·재무 분해를 재생성했고, C201발표일·192완전입력·62구간·53전환 및2660예측행을 재현했다. CSV54개 대조에서 비교한 기존 값은 모두 같았다(50개 byte동일, 나머지는 허용 주석/정밀도 차이). 합성20개 테스트와 설치 의존성 검사는 별도다. 공개 verify-inputs는 전달108/생성10을 나누며 compare가 기준54CSV를 대조한다. A 원문추출표→보조기업 포함 채택FY파일 자동 조립은 미포함이며 그 채택 입력을 별도 전달받아 지표를 생성한다. 자세한 적용 범위는 RESEARCH_REPRODUCIBILITY를 따른다.

자료의 원문 단위·회계범위·판본 조건을 보존했다. 한익스프레스 FY2022 소스 성격, 인터지스 FY2020 첨부 비교열 최종성은 해결된 것으로 표시하지 않았다. 실제 과거 공개시각과 예측 빈티지는 미검증, 과거68/62예측행은 입력 부재다. 모델 우월성/회사 원인/제안 효과를 확증하지 않는다. 연구는 **CONDITIONAL_REVIEW / 팀 공동 확인 전**이다.

원 C 출력의 과거 QA 필드는 수정하지 않는다. 패키지 자체의 실제 독립 검수 판정은 아래 기록을 따른다.

## 독립 검수 기록

Vera / Claude Sonnet 5.5: 최종 검수 SHA **e010d8ad1bc6c8265aeb9aa75be73f6c51ebba5f**, **PASS_IN_SCOPE**. 초기 입력 계약·재현 절차·추가 입력/잠금 경계 지적을 수정하고 P0~P2가 남지 않았음을 확인했다. 공식 core6·guard11 통과, 이관 해시19/19·공개 패키지 검사 통과. forecast3은 Python3.13 보조 통과이며 지정3.12 원 재현이 아니다. 원자료/원본함수/실제수치 대사는 검수 범위 밖이다.

Research Editor / Claude Sonnet 5.5: 같은 **e010d8a**에서 **PASS_IN_SCOPE**, P0~P2 없음. 문서·공개 코드의 입출력/실행 경계, 합성20건·pip check·패키지 검사를 확인했다. 검수 환경 두 개 모두 Python3.13.3이므로 forecast fixture는 보조 결과이며 지정3.12 실데이터 재현은 작성자 범위다. 이 SHA 뒤의 인계 상태 기록 변경은 문서만 해당한다.

원자료를 포함한 Claude 검수 요청은 외부모델에 비공개 입력이 전달될 수 있다는 이유로 자동 승인 심사에서 거부됐다. 별도 worktree의 Git tracked 공개 코드·문서만 검수했다. 원자료 독립 QA를 완료로 표시하지 않는다.

남은 P3: Windows 보고서 파일 교체가 일시 잠금으로 실패할 수 있어 **종료코드가0이 아니면 JSON의 과거 상태를 신뢰하지 않는다**. validator 실패 항목 목록은 콘솔에 있고 JSON에는 FAIL/error만 남을 수 있으므로 콘솔도 보존한다. legacy 취득목록에 필수 retrieved_utc가 없으면 KeyError로 중단한다(작성자 실제 사본의 a-legacy 재실행은 통과). 루트 README는 기존 파일 보존을 위해 수정하지 않았으므로 PR 본문의 research/README 진입 링크를 사용한다. 원 검수 보고서는 각 QA worktree의 `_local/qa/FINAL_PUBLIC_RECHECK.md`에 보관하고 공개에는 이 요약만 넣었다.

검수 원문은 비공개 로컬 `_local/qa`에 보존하며 원자료·개인 경로가 포함될 수 있는 보고서는 자동 커밋하지 않는다. 검수한 SHA·판정·수정 사항은 완료 후 여기에 요약한다.

## 로컬 체크포인트

**작성자 로컬 기록(팀원 clone에 없음):** 새 clone의 `_local/work`는 입력/생성물, `_local/core-venv`와 `_local/venv`는 실제 사용 환경(README의 forecast-venv에 해당), `_local/reference`는 비공개 기준54CSV, `_local/raw_recheck.json`과 `_local/*.log`는 실행 증빙이다. 재실행 보고서는 work의 `comparison_all.json`, `input_verification_all_delivered.json`, `input_verification_all_generated.json`, `validation_all.json`이다. `_local/new-lock-work`는 원 잠금 없이 같은 필수 입력으로 새 잠금 생성·평가·재실행을 확인한 별도 사본이다. 원본 연구 폴더에 쓰거나 기존 서버를 종료하지 않았다. 웹 미리보기 서버는 필요 없다.

## GitHub 인계 상태

**2026-12-02 반영 완료:** 새 브랜치 `feat/research-a-c-reproducibility`를 원격에 push했고, 별도 **[Draft PR #3](https://github.com/hyemin138/corp-analysis-web/pull/3)**을 생성했다. [실행 README](https://github.com/hyemin138/corp-analysis-web/blob/feat/research-a-c-reproducibility/research/README.md)가 팀원의 진입점이다. GitHub 연결 앱의 PR 생성 권한403은 기존 GitHub CLI 인증으로 해결했다. 최종 HEAD는 PR의 head commit 및 `git rev-parse HEAD`로 확인한다. 공개 코드 독립 검수 기준은 e010d8a이며 이후 변경은 인계 문서 기록뿐이다. main 병합·자동 병합·운영 배포는 수행하지 않았다.

팀 검토에서는 필요한 입력에 접근 가능한지, 공시 판본 조건을 수용할지, 두 계산 환경을 설치할 수 있는지 확인한다. 원 계산·모델을 개선하거나 교차분석을 추가하는 작업은 이 PR의 범위가 아니다.

## Ready for review 인계

후속 사용자 지시에 따라 기존 검증을 재사용해 PR #3의 최종 범위·문서·변경 파일·병합 조건을 점검했다. **READY_FOR_MERGE_REVIEW**, 남은 필수 문제 없음이며 상세 증빙과 팀 확인사항은 [PR3_MERGE_REVIEW.md](PR3_MERGE_REVIEW.md)에 있다. 과거의 Draft 유지 지시는 이 후속 Ready 전환 지시로 대체되며, GitHub의 실제 현재 상태는 PR 화면을 따른다. main 병합·자동 병합·배포는 계속 수행하지 않는다. 새 원자료 제공·추가 Claude 검수·연구 재실행도 하지 않았다.
