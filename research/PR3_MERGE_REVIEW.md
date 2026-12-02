# PR #3 최종 검토와 병합 안내

**판정: READY_FOR_MERGE_REVIEW.** A·C 연구 코드 보존·재사용이라는 이번 범위에서 남은 필수 문제는 없다. 이는 팀의 승인이나 main 병합을 뜻하지 않는다. 연구 상태는 **CONDITIONAL_REVIEW / 팀 공동 확인 전**이다.

## 확인한 범위

|항목|확인 결과|
|---|---|
|A 코드|원문 캐시 추출·회계범위/기간/부호/단위 처리, 지표, OP 연결, GP 분해, 사업표, 직접6개사 비교, CFO/WC 및 검산 포함|
|C 코드|운임·통항 정제, 날짜·가용시각·결측, 고정 시장 상태·구간·전환, EUMED 특징·11사양·평가·불확실성·민감도 포함|
|범위 제외|B 담당자 및 ABC/BC 교차분석 구현·조인·fixture·Provider 없음. C 모델 평가 자체의 HAC/bootstrap/Holm은 유지|
|불필요한 파일·보안|원자료·생성 결과·venv·캐시·임시 파일은 Git에서 제외. 공개 JSON은 코드 출처·파일 해시·비교 규칙 메타데이터뿐. 같은 목적의 임시/백업 사본 없음|
|실행 문서|README의 stage와 코드 경로, core/forecast 환경, 입력 계약·생성 단계·검산 명령이 현재 코드와 일치|
|변경 범위|research/ 및 .gitignore·.gitattributes·.env.example. 기존 웹·DB·팀원 코드·PR #2는 수정하지 않음|
|기존 검증 재사용|공개 코드 QA e010d8a 이후 Python 코드·테스트·requirements·데이터 계약 해시는 동일. 새 분석·모델 실행이나 원자료 Claude 제공 없음|

최종 채택 코드의 대응은 [SOURCE_CODE_MANIFEST.json](SOURCE_CODE_MANIFEST.json) 19개 이관 항목과 [코드 인벤토리](RESEARCH_CODE_INVENTORY.md)에서 확인한다. 원본·이관 판본과 이전 검산 증빙을 재사용했으며 모든 과거 실험·보고서·수집기를 저장한 PR은 아니다.

## A FY 입력의 명시적 한계

**원문 추출표 → 보조기업 포함 채택 FY 입력의 자동 조립 코드는 포함하지 않았다.** DART 원문만 받아 A 전체를 자동 조립할 수 있다고 해석하면 안 된다. 이 PR은 채택 FY 입력을 확보한 뒤 정규화·분석을 재현하는 범위다.

팀원은 연구자료 담당자로부터 다음을 **비공개로 별도 전달**받아야 한다.

|준비할 파일|역할|
|---|---|
|a_company/metric_inputs/financial_panel.csv|채택 FY 원금액·판본·출처·원가 부호 계약. a-metrics의 입력|
|a_company/metric_inputs/legacy_peer_panel.csv|채택 4개사 FY/M9 패널. M9 결합 및 원문 재추출 대조|
|a_company/metric_inputs/selection.csv|회사 ID·role·fit_eligible 등 채택 대상|
|a_company/metric_inputs/business_classification.json|classes와 boundary_uncertain을 포함한 채택 사업분류|
|a_company/inputs/financial_panel.csv|최종 채택 110×73 패널. a-analyze 입력 및 생성 지표 패널 대조 기준|
|원문 캐시·dart_reports.json 및 기타 입력|원문 추출·출처 대사와 독립 단계 실행. 전수 파일/컬럼은 입력 계약과 manifest 참고|

배치 위치는 README 기본 work-dir 아래다. 입력108개·생성10개·기준54CSV의 파일명/해시는 [입력 계약](RESEARCH_DATA_REQUIREMENTS.md)과 REPRODUCTION_MANIFEST.json을 따른다. 자료를 GitHub에 추가하지 않는다. 입력 접근이 없는 팀원은 코드 검토는 가능하지만 실제 결과 재현은 입력 대기다.

## 검증과 GitHub 병합 조건

기존 작성자 검증은 A252셀·110×73 패널, C192완전입력·62구간·53전환·2660예측행, 기준54CSV 및 입력 해시, 합성20건·의존성·Git 내보내기 검사다. Vera와 Editor는 e010d8a의 공개 코드·문서·합성 범위에서 PASS_IN_SCOPE이며 P0~P2가 없다. 실제 원자료 독립 QA는 미실시이고 이번에는 추가 요청하지 않았다. 자세한 범위는 [재현 문서](RESEARCH_REPRODUCIBILITY.md)와 [인계 문서](RESEARCH_GITHUB_HANDOFF.md)를 따른다.

2026-12-02 확인한 GitHub 조건:

- base main: d166d2d7ee5866d83b613194e78a97f3457d521f.
- GitHub REST/GraphQL 모두 MERGEABLE / CLEAN, 충돌 없음.
- branchProtectionRule=null, 활성 ruleset/branch rule 없음. 필수 CI·필수 승인 규칙은 구성되어 있지 않다.
- statusCheckRollup이 비어 있고 저장소에 Actions workflow가 없다. **CI 통과로 표시하지 않는다.** 기존 로컬 검사와 독립 공개 QA를 검토 근거로 사용한다.
- GitHub 제출 review·미해결 review thread 없음. 실제 팀 승인은 별도로 받아야 한다.
- autoMergeRequest=null. Ready 전환만 수행하며 main 병합·자동 병합·배포는 하지 않는다.

## 팀원이 병합 전에 확인할 것

1. FY 자동 조립 미포함 범위와 비공개 채택 입력의 제공 담당·접근 경로를 수용한다.
2. Python3.13(core)/3.12(forecast) 환경 및 README의 실행 순서를 확인한다. 전체 연구 재실행은 이번 검토의 필수 조건으로 추가하지 않았다.
3. 공시 판본 조건, 68/62 예측행 미복구, 과거 공개시각·미래기간 성능 미검증, 모델 우월성 미확증을 보존한다. 원자료 독립 QA가 완료됐다고 승인하지 않는다.
4. 인계 문서의 P3(Windows 보고서 교체, 실패 상세의 콘솔 의존 등)를 확인한다. 종료코드가0이 아니면 과거 JSON 상태를 신뢰하지 않는다.
5. PR의 최신 head와 main이 검토 후 바뀌지 않았는지, GitHub가 계속 충돌 없음으로 표시하는지 확인한다. 충돌이나 필수 검사가 생기면 먼저 해결한다.
6. 팀 승인 후 PR #3의 GitHub 병합 버튼으로 연구 코드만 반영한다. PR #2는 별도 검토한다. 이 문서는 병합 실행이나 배포를 승인하지 않는다.
