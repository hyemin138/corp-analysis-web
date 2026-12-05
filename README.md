# 태웅로직스 기업분석 · BOOST

2025년 매출 성장에도 수익성이 악화된 회계 항목을 확인하고 고객산업·외부시장의 설명 범위를 검토하는 통계컨설팅 기말 프로젝트입니다. A·B·C를 하나의 인과모형으로 보지 않습니다. D의 계약·시장·채권·비용 개선안과 시뮬레이션은 제안이며 실제 효과가 아닙니다. 연구 상태는 `CONDITIONAL_REVIEW`입니다.

## 범위

| 폴더 | 내용 |
|---|---|
| `preprocessing/a_company` | 저장된 DART 원문 추출, 단위·계정·연결/FY/M9 정리, 재무지표 |
| `analysis/a_company` | 이익·사업표·직접 비교기업 6개사·채권·현금흐름과 원문 검증 |
| `preprocessing/b_customer`, `analysis/b_customer` | 팀원 B 수집·정제·분기·지역 분석. 이번 정리에서 코드 변경 없음 |
| `preprocessing/c_external` | KCCI·SCFI·CCFI·PortWatch 정제·관측 시점 처리 |
| `analysis/c_external/regime` | 9개 설명 상태·구간·전환 |
| `analysis/c_external/forecast` | 기존 28일 목표·11사양 학습·오차·구간·bootstrap/HAC/Holm |
| `research` | 공통 실행·입력 계약·검증·테스트. 두 JSON은 원자료 값 없는 식별자·해시·대조 규칙 |
| `prototype/build_submission.py` | 기존 A/C 실행 진입점 재사용, v3 PDF·출처 연결 |
| `prototype/b_customer.html` | 기존 팀원 B HTML, 바이트 변경 없음 |
| `analysis/abc_cross`, `analysis/d_strategy`, `web`, `db` | 기존 팀 영역. 이번에 교차·D 신규 모델, DB 구축·운영 배포를 하지 않음 |

통합 HTML은 A 재무진단 → B 고객산업 → C 외부시장(시장·통항·상태 비교·예측의 4영역) → D 4대 전략입니다. 이전 C 전용 6화면과 구분합니다. 채택 통합판은 일부 C 상세표·항로 비교 CSV를 숨겼으므로 과거 전체 기능과 동일하다고 보지 않습니다. 표시되는 주요 CSV·차트 확대·PNG 기능과 숨겨진 상세 기능은 구분합니다. 완전 실행형 HTML·PDF·데이터는 로컬 제출물입니다.

## 환경

저장소 루트에서 Python 3.13(A·상태)과 3.12(예측)를 분리합니다. 경계값과 모델을 보존하기 위해 수치 패키지를 임의로 최신화하지 않습니다.

```powershell
py -3.13 -m venv .venv-core
.venv-core\Scripts\python -m pip install -r research/requirements.txt
py -3.12 -m venv .venv-forecast
.venv-forecast\Scripts\python -m pip install -r analysis/c_external/forecast/requirements.txt
```

핵심은 NumPy 2.2.6 / pandas 2.2.3, 예측은 NumPy 2.3.5 / pandas 3.0.1의 기존 환경입니다. B에는 pandas·matplotlib·**SciPy**가 필요하고 PDF 마진 추출에는 pdfplumber도 필요합니다. 실행 순서는 기존 B README를 따릅니다. API 재수집은 개인 인증키가 필요하며 키를 커밋하지 않습니다.

## 데이터 준비

실제 원자료·정제 CSV·예측 관측행·연구 JSON·캐시·PDF·ZIP·내장 데이터 HTML은 새 커밋에 넣지 않습니다. `.env`, `data/`, `_local/`, 가상환경도 제외합니다. GitHub 공개와 팀 내부 전달은 별도 권한입니다. SCFI·CCFI 및 파생 예측 결과 등 이용조건 확인 전 실행형 HTML을 공개 배포하지 마세요. 기존 팀원 B HTML의 내장 데이터 공개 조건도 팀 확인 대상으로, 이번 정리가 재배포 허가를 인증하지 않습니다.

팀 ZIP은 160항목, 카탈로그 66항목(물리 CSV 65개)의 표준 분석자료입니다. `00_START_HERE` 정의서·출처·품질 기록을 먼저 읽습니다. CSV는 국가코드 `NA`(나미비아)를 보존하도록 `dtype=str, keep_default_na=False, encoding='utf-8-sig'`로 읽고 필요한 열만 수치화합니다.

팀 공통/B 문서의 `data/01_A_COMPANY` 등은 ZIP 최상위 `TAEWOONG_TEAM_DATA_FINAL/` 안의 **내용**을 `data/`에 풀어 둔 위치를 뜻합니다. ZIP 원형을 유지하면서 검증하려면 다음처럼 별도 위치에 풀 수 있습니다.

```powershell
Expand-Archive data/TAEWOONG_TEAM_DATA_FINAL.zip -DestinationPath _local/team-package
Push-Location _local/team-package/TAEWOONG_TEAM_DATA_FINAL
python -B 06_SUPPORT_REFERENCE/code/verify_team_data.py
Pop-Location
```

아래 SHA 입력 이식 명령은 ZIP을 직접 읽으므로 미리 풀 필요가 없습니다. `data/`의 표준 데이터와 실행용 `_local/work` 스냅숏은 역할이 다릅니다. B 원코드는 B README에 적힌 같은 폴더 입력 배치 방식을 유지합니다.

B는 ZIP의 `trade_raw.csv`·분기 마진·국가 매핑을 B README의 입력 이름으로 복사하면 API 재조회 없이 정제·분기 집계·기본/지역 분석을 실행할 수 있습니다. 이번에 사용한 로컬 원응답과 ZIP의 `trade_raw.csv`는 SHA가 같습니다. DART PDF 15개로 마진 자체를 다시 복원하는 단계는 별도 입력이 필요합니다.

```powershell
.venv-core\Scripts\python -B -m research.import_team_data data/TAEWOONG_TEAM_DATA_FINAL.zip --work-dir _local/work
```

이 명령은 입력 계약과 **SHA가 같은 파일만** 배치하고 부족한 경로를 출력합니다. 현재 직접 일치 입력 2개 외에 추가 비공개 입력 91개가 필요합니다. 원 설계 잠금 관련 파일은 별도입니다. ZIP만으로는 표준 분석자료 열람·대조가 가능하지만, 이 2개만으로 A·C 실행 단계를 완료할 수 없습니다. 비슷한 판본으로 대체하지 않습니다.

전체 재현에는 승인된 입력 스냅숏을 `_local/work/{a_company,regime,forecast}`에 둡니다. 정확한 상대경로·SHA·생성 단계는 `research/REPRODUCTION_MANIFEST.json`의 `inputs`입니다(전달 108개·생성 10개). 보관 비교 결과는 `_local/reference`에 같은 상대경로로 둡니다. 원문과 값은 저장소에 없습니다.

A 채택 입력의 예는 `a_company/metric_inputs/financial_panel.csv`, `legacy_peer_panel.csv`, `dart_reports.json`입니다. 별도 재무를 시험하려면 연결 스냅숏과 섞지 말고 별도의 `--work-dir`을 사용합니다. 원 예측 잠금을 재현할 때는 `forecast/inputs`의 파일 집합도 잠금과 정확히 일치해야 합니다. 잠금 쌍 중 하나만 있으면 중단합니다.

## 실행 순서

```powershell
.venv-core\Scripts\python -B -m research.run verify-inputs
.venv-core\Scripts\python -B -m research.run a-legacy
.venv-core\Scripts\python -B -m research.run a-dart
.venv-core\Scripts\python -B -m research.run a-preprocess
.venv-core\Scripts\python -B -m research.run a-metrics
.venv-core\Scripts\python -B -m research.run a-analyze
.venv-core\Scripts\python -B -m research.run validate --area a
.venv-core\Scripts\python -B -m research.run c-preprocess
.venv-core\Scripts\python -B -m research.run c-regime
.venv-forecast\Scripts\python -B -m research.run c-features
# audit/design_lock.json과 implementation_amendment.json을 함께 받은 경우에만 실행.
# 둘 다 없는 새 로컬 실행은 아래 prepare_lock을 건너뛰고 c-fit으로 진행.
if ((Test-Path _local/work/forecast/audit/design_lock.json) -and (Test-Path _local/work/forecast/audit/implementation_amendment.json)) {
    .venv-forecast\Scripts\python -B -m research.prepare_lock
}
.venv-forecast\Scripts\python -B -m research.run c-fit
.venv-forecast\Scripts\python -B -m research.run c-evaluate
.venv-core\Scripts\python -B -m research.run validate --area c
.venv-core\Scripts\python -B -m research.run verify-inputs --phase generated
.venv-core\Scripts\python -B -m research.run compare
```

`--work-dir`로 입력·출력 루트를, `compare --reference-dir`로 비교 결과 위치를 변경합니다. 원 설계 잠금 쌍을 받았다면 `prepare_lock`은 원 코드→현재 경로 이식의 해시 연결만 기록하며 설계·학습 조건은 바꾸지 않습니다. 원 쌍 없이 생성한 잠금은 `NEW_LOCAL_LOCK`으로 구분합니다. 검증을 없애는 `-O`는 금지합니다.

A 출력은 `a_company/results/financial_panel.csv`, `A_GROSS_PROFIT_DECOMPOSITION.csv`, `A_SEGMENT_PROFITABILITY.csv`, `A_PEER_COST_MARGIN_COMPARISON.csv`, `A_BAD_DEBT_WORKING_CAPITAL.csv`, `logs/financial_cfo_bridge.csv`입니다. C는 `regime/analysis`에 상태·구간·전환, `forecast/results/`에 `predictions_all.csv`와 성능·대응손실·구간·민감도를 생성합니다(잠금·진단 일부는 `audit/`, 요약은 `dashboard/`). `compare`는 보관된 54개 CSV와 대조합니다.

## 확인값과 재현 한계

- FY2024→2025 연결 매출 +7.04%, 원가 +9.41%, 영업이익률 3.91→0.20%. 영업이익 감소 385.73억은 총이익 감소 139.60억·대손 관련 비용 증가 114.92억·기타 판관비 증가 131.20억의 회계 분해입니다(표시 반올림). 종합물류 사업표 총이익 감소 135.01억은 연결조정 전으로 별도 합산하지 않습니다.
- 직접 6개사의 회사별 영업이익률 변화 중앙값 약 −0.364805%p(태웅 제외). 동일 9개월 CFO 2025년 +79.03억 → 2026년 −161.68억과 FY2025 연간 +302.65억을 구분합니다.
- C 완전입력 192개·9상태·62구간·53전환. 규칙 상태는 위험등급·자연 군집이 아닙니다. EUMED는 `(2×유럽+지중해)/3`, 목표는 달력 28일 후 `100×로그변화`입니다.
- 80원점·11사양: Ridge MAE 약 14.349·방향 정확도 73.75%, Ridge+SCFI MAE 약 14.253, Naive 약 16.455. Ridge 약 12.8% MAE 감소는 관찰값이며 다중비교 보정 후 우월성 미확증입니다. 후향 평가와 미래 성능은 다릅니다.
- 기존 교차는 분기 15개·연간 6개·월별 46개를 구분합니다. 수준–사업표 마진 Pearson r≈0.040783, p≈0.885258; 변동성 Spearman ρ≈−0.621429, 원 p≈0.013402, 9검정 Holm p=0.120618입니다. 예측 Holm과 다른 검정군이며 인과 근거가 아닙니다. 교차 구현은 A·C 재현 업로드 범위에서 제외합니다.
- 최초 A 원문 추출에서 확대기업 전체 110행 채택 입력을 자동 조립하는 코드는 현재 없습니다. 채택 입력 사용과 252셀 원문 대조를 구분합니다. 보고서 추가 TEU·채권 경과기간·차입/이자·한솔 비교는 기존 코드·원문이 확인되는 범위만 검증하고 누락 파이프라인을 새로 만들지 않습니다.
- 과거 68·62원점 원예측행이 없는 비교는 재현 완료가 아닙니다. 2026.9 차입·채권·LTM 외부 집계 참고값은 원공시 대조 전 핵심 확정 근거가 아닙니다. 발표자료는 미제공으로 별도 검증 대상입니다.
- 한익스프레스 FY2022는 2023년 7월 접수 소스의 성격, 인터지스 FY2020은 주주총회 첨부 비교열을 최종 판본으로 인정하는 조건이 미해결입니다. 기존 QA의 판본 조건을 유지하며 이번 원문 셀 일치를 법적 최종성·전수 판본 승인으로 확대하지 않습니다.
- SCFI·CCFI 가용일은 등록일+1일, 민감도는 등록일+8일이라는 가정입니다. 실제 과거 최초 공개시각과 빈티지는 미검증인 소급 스냅숏입니다. 새 미래기간 성능·기업효과를 검증한 것이 아닙니다.

## HTML 제작·실행

```powershell
.venv-core\Scripts\python -m pip install -r prototype/requirements.txt
.venv-core\Scripts\python prototype/build_submission.py --source data/ABCD_original.html --pdf data/report_v3.pdf --b-html prototype/b_customer.html --output _local/submission
```

원본을 덮어쓰지 않습니다. 승인된 **29쪽 PDF가 내장된 원본 HTML만** 입력합니다. 이미 변환한 결과를 다시 넣으면 안 됩니다. 입력 HTML SHA-256은 `a3f69d026d585fe2c429ad5e1df80e9d711eb417287af0ccc45db049244292cd`, v3 PDF는 `68fb2aa7ecd85ca8243231dd041a8cde0021019bbd81f39d07435eb25a712f86`입니다. 기존 PDF를 v3 31쪽 동일 바이트로 교체하고 본문·표·그림 대조에 따른 출처·다운로드 연결을 갱신합니다. v3 31쪽은 AI 사용 기록입니다. A/C는 기존 영역별 템플릿·실행 코드·라우터를 재사용하며 통계·디자인을 다시 만들지 않습니다. B는 지정한 팀원 파일을 바이트 그대로 사용합니다.

생성된 통합 HTML 또는 `03_개별대시보드/*_dashboard.html`은 Chrome/Edge에서 더블클릭합니다. 로컬 전달물에는 서버·설치가 필요 없지만 외부 참고문헌은 인터넷이 필요합니다. 받은 사람이 내장 데이터·PDF를 추출할 수 있습니다. 권한 범위를 넘어 전달·업로드하지 마세요. 승인된 비공개 HTML/PDF가 필요한 빌더이며 공개 저장소만으로 즉시 데이터 화면이 나오는 버전은 아닙니다.

변경 전후 출처·승인 입력 해시·출력 해시는 출력 폴더 옆 `<출력폴더명>_build_audit.json` 한 개에 저장됩니다. 이전 산출물 기록도 유지하려면 새 출력 폴더명을 지정합니다.

## 검증

```powershell
.venv-core\Scripts\python -B -m unittest discover -s research/tests -p test_research.py -v
.venv-core\Scripts\python -B -m unittest discover -s research/tests -p test_guards.py -v
.venv-forecast\Scripts\python -B -m unittest discover -s research/tests -p test_forecast.py -v
.venv-core\Scripts\python -B -m research.check_package
# HTML 빌드 의존성 설치 후 판본·출처·덮어쓰기 가드 4개
.venv-core\Scripts\python -m pip install -r prototype/requirements.txt
.venv-core\Scripts\python -B -m unittest prototype.test_submission -v
```

20개 단위 테스트는 결측·경계·누수·보정·실패 시 이전 PASS 제거를 검사합니다. 실제 재현은 `validate`·`compare`를 별도로 실행합니다. 코드 이식의 계산 AST 대조는 작성자의 별도 로컬 검사이며 도구·결과는 비공개 로컬 검증 폴더에 있습니다(`check_package`의 AST parse는 문법 검사). 실제 입력·출력·브라우저 증빙도 그 폴더에 보존합니다. 단위 테스트만으로 재학습·독립 검수 완료를 주장하지 않습니다.

## 팀과 협업

| 이름 | 주 담당 분석 | HTML | 웹·DB |
|---|---|---|---|
| 정혜민 (팀장) | B 고객산업 | B | |
| 김승범 | A 회사 | A, ABCD 통합 | |
| 박수용 | C 외부환경 | C | |
| 이예진 | A 회사 | | React·Supabase |

역할은 최신 main의 팀 기록을 유지했습니다. 분석 방향·데이터 수집·D는 공동 검토이며 기여율·동료평가 점수를 임의 산정하지 않습니다. 이번 코드 경로 정리·실행 검사·HTML 연결 수정에는 Codex, 공개 코드 독립 검수에는 Claude를 사용했습니다. 자동 출력은 실제 실행·해시·결과 대조와 구분해 검증하며, 검수의 원자료 접근 제한을 유지합니다. 기존 연구의 AI 사용 고지는 비공개 v3 PDF 31쪽, 내장 라이브러리 고지는 로컬 HTML에 남아 있습니다. 이 저장소에는 현재 프로젝트 LICENSE/NOTICE가 없으며 새 사용권을 지정하지 않았습니다. 저작권 귀속·공개 라이선스 선택과 외부 자료 이용권은 팀 결정사항입니다. 설치하는 각 의존성 패키지에는 그 패키지의 라이선스가 적용됩니다. 프로젝트의 저작자·연구 이력은 바꾸지 않습니다.

최종 제출 검토는 기존 [PR #3](https://github.com/hyemin138/corp-analysis-web/pull/3) 하나로 모읍니다. 최신 main과 기존 PR3의 채택 A·C 계산을 보존하고 경로·안내·데이터 없는 HTML 빌더를 반영합니다. [PR #2](https://github.com/hyemin138/corp-analysis-web/pull/2)의 과거 `web/c-market` 탐색 앱은 채택 통합 HTML의 C4영역과 구조가 달라 통째로 가져오지 않습니다. 검증된 최종 통합 HTML의 기존 격리 진입점을 빌더 입력으로 재사용하며 TSX를 추론 재작성하지 않습니다. 따라서 PR2를 함께 병합하면 과거 앱이 중복 추가됩니다. PR2를 임의 종료하지 않고 최종 제출에 필요한 웹 통합 범위는 팀이 이 PR에서 확인합니다. 완전한 React·DB 재구축까지 완료했다고 주장하지 않습니다. main 직접 push·병합·운영 배포와 B·DB 소스 임의 수정은 하지 않습니다.

### 협업 규칙

최신 main의 원자료 → 전처리 → 분석 → 브리핑보드 흐름과 `preprocessing/<관점>`, `analysis/<관점>`, `prototype`, `web`, `db`, 비공개 `data` 구분을 유지합니다. Supabase 적재·전체 웹 연결은 후속 팀 구현이며 이 제출본의 단일 데이터 공급원으로 확인된 상태는 아닙니다.

- `main`은 항상 동작하는 상태를 유지합니다. 팀원은 main 기준 개인 브랜치에서 작업하고 직접 push 대신 PR을 사용합니다. 커밋은 `기능:`, `데이터:`, `분석:`, `수정:`, `문서:`, `설정:` 등 `분류: 한 일` 형식입니다. 팀장이 확인 후 직접 병합할 수 있으며 이번 자동 작업은 main을 변경하지 않습니다.
- 원자료 정제는 `preprocessing`, 검정·모델링은 `analysis`, HTML 빌드는 `prototype`, React는 `web`, SQL·RLS는 `db`에 둡니다. 관점 이름 `a_company`, `b_customer`, `c_external`, `abc_cross`, `d_strategy`를 사용합니다. 새 파일의 실행·입출력은 관련 README에 반영합니다.
- 파일·함수의 목적과 입력·출력을 짧게 설명하고 복잡한 단계만 주석을 남깁니다. 불필요한 장문·이모지는 쓰지 않습니다. 서로 import하는 파일의 상대 구조를 보존합니다.
- 데이터·PDF·엑셀·키는 올리지 않습니다. B 복사 실행의 `output`, `dart_pdfs`, 입력 CSV도 추적 제외 대상입니다. B 설치 예: Python 3.13 환경에서 `python -m pip install pandas matplotlib scipy pdfplumber`. 작성자는 NumPy 2.2.6/pandas 2.2.3을 유지한 별도 복사본에서 정제·분기 집계·기본 분석·지역 분석 4단계를 실행했습니다. DART PDF 15개로 마진을 복원하는 단계는 입력 부족으로 미검증입니다.
