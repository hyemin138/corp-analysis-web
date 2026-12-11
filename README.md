# corp-analysis-web

태웅로직스 기업분석 리포트 및 웹서비스 (통계컨설팅 기말 프로젝트)

## 프로젝트 개요
- 분석 대상 : 태웅로직스 (국제물류 · 운송 설계 · 주선 · 통관)
- 핵심 문제 : 2025년 매출은 늘었는데 영업이익은 왜 크게 줄었는가
- 분석 결과를 경영진용 웹 브리핑보드로 제공

### 분석 관점 (A · B · C · D)
| 관점 | 질문 | 폴더 |
|---|---|---|
| A 회사 | 영업이익 감소는 어디서 생겼나 (재무 진단, 경쟁사 비교, 매출채권) | `analysis/a_company/` |
| B 고객산업 | 주력 화주(석유화학) 수출 변화가 이익률과 연결되나 | `analysis/b_customer/` |
| C 외부환경 | 해상운임·통항 변화가 원인인가, 운임 예측은 쓸 만한가 | `analysis/c_external/` |
| D 경영전략 | A·B·C 근거로 무엇을 할 것인가 (전략·KPI·기대효과) | `analysis/d_strategy/` |
| A·B·C 교차 | 운임·수출·마진을 같은 기간으로 묶어 관계와 반례 확인 | `analysis/abc_cross/` |

## 링크
- 배포 주소 : (배포 후 작성)
- 보고서 (Notion) : (링크 작성)
- 발표자료 : (링크 작성)

## 기술 스택
- 분석·전처리 : Python
- 시안 : HTML
- 웹 : React
- DB·인증 : Supabase
- 배포 : Vercel

## 폴더 구성
```
corp-analysis-web/
├── preprocessing/              # 원자료 → 분석용 데이터 정제
│   ├── a_company/              # A: DART 공시 재무·사업 원문 수집 정리
│   ├── b_customer/             # B: 관세청 PE·PP 수출 수집·정제, 종합물류 분기 마진 복원
│   └── c_external/             # C: 운임·통항 원자료 정제
├── analysis/                   # 분석·검정·모델링
│   ├── a_company/              # A: 재무지표, 영업이익 감소 분해, 경쟁사 비교
│   │   └── deep_reference/     # A: 심층 회계 분석 (총이익 분해, 사업부문, 현금흐름 검증)
│   ├── b_customer/             # B: 수출 물량·단가와 마진 비교, 목적지·국가 집중도
│   ├── c_external/             # C: 운임 9개 상태·구간·전환, 항로별 통항 비교
│   │   └── forecast/           # C: 운임 예측 11개 모델 비교 (경보용)
│   ├── abc_cross/              # A·B·C 분기 교차분석 (운임–마진 상관, 반례)
│   └── d_strategy/             # D: 4대 전략·KPI·기대효과 가정 (코드 없음)
├── prototype/                  # 브리핑보드 HTML 시안 (관점별 + 통합본, 배포 안 함)
├── web/                        # 실제 웹 브리핑보드 (React, Vercel 배포)
├── db/                         # Supabase 테이블·RLS 보안 설정
└── data/                       # 저장소에 없음, 팀 공유 데이터를 풀어 두는 곳 (「데이터 준비」)
```
- 각 폴더의 실행 순서·입출력 파일은 폴더 안 README 참고

## 데이터 흐름
원자료 → `preprocessing/` (정제) → `analysis/` (분석·모델링) → Supabase 적재 → `web/` 브리핑보드
- 보고서·발표·웹의 수치는 모두 분석 결과 한 곳(Supabase)에서 가져옴 (수치 불일치 방지)
- `prototype/`의 HTML 시안은 `web/` 화면 구성의 기준

## 데이터 준비
- 데이터는 저장소에 올리지 않음 (공공 데이터 재배포 권한 미확인, 팀 내부 연구용)
- 팀 공유 ZIP(`TAEWOONG_TEAM_DATA_FINAL.zip`)의 내용을 저장소 루트의 `data/`에 풀면 코드 README의 경로와 맞음 (`data/`는 `.gitignore`에 등록)
- 먼저 읽을 문서 : `data/00_START_HERE/README.md` (데이터 사전·카탈로그)
- 데이터 검증 : `cd data && python -B 06_SUPPORT_REFERENCE/code/verify_team_data.py`
- CSV는 문자열로 읽기 : `pd.read_csv(path, dtype=str, keep_default_na=False, encoding='utf-8-sig')` (국가코드 `NA` = 나미비아, 결측 아님)

## 팀원 및 역할
| 이름 | 분석 (주 담당) | 브리핑보드 시안(HTML) | 웹·DB |
|---|---|---|---|
| 정혜민 (팀장) | B 고객산업 | B 화면 | |
| 김승범 | A 회사 | A 화면, A·B·C·D 통합 | |
| 박수용 | C 외부환경 | C 화면 | |
| 이예진 | A 회사 | | 웹 구현(React), DB(Supabase) |

- 관점별로 주 담당을 나눴지만, 분석 방향과 결과는 팀 회의에서 함께 검토하고 정함
- 데이터 수집과 D 경영전략(결론)은 팀 전체가 함께 진행

## 협업 규칙
### 커밋 메시지
`분류: 한 일` 형식으로 작성
- `기능:` 새 기능 추가
- `수정:` 버그 수정
- `데이터:` 전처리 코드·데이터 추가·변경
- `분석:` 통계 분석 추가·변경
- `문서:` README 등 문서
- `설정:` .gitignore, 패키지, 배포 설정

### 작업 방식
- `main`은 항상 동작하는 상태로 유지
- 팀원은 각자 브랜치에서 작업 후 Pull Request로 병합 (`main` 직접 푸시 불가)
- 팀장은 `main`에 직접 병합 가능
- `.env`(Supabase 키 등)는 절대 커밋하지 않음

## 파일 추가 방법

### 어디에 넣나
| 파일 종류 | 위치 | 예 |
|---|---|---|
| 원자료 수집·정제 코드 | `preprocessing/<관점>/` | `preprocessing/c_external/build_market_features.py` |
| 분석·검정·모델링 코드 | `analysis/<관점>/` | `analysis/c_external/forecast/forecast_models.py` |
| HTML 시안 | `prototype/` | `prototype/c_external.html` |
| React 웹 | `web/` | |
| 테이블 SQL·RLS | `db/` | |
| 데이터(CSV·PDF·엑셀) | 올리지 않음 | 팀 공유 ZIP으로 전달 |

- 관점 폴더 이름 : `a_company`, `b_customer`, `c_external`, `abc_cross`, `d_strategy`
- 서로 불러 쓰는(`import`) 코드는 같은 폴더에 둠
- 새 파일을 넣으면 그 폴더 README의 파일 구성(실행 순서)에 한 줄 추가

### 순서 (팀원)
1. GitHub 저장소에서 `main` 기준으로 브랜치 만들기 (예: `c-external-features`)
2. 그 브랜치에서 위 표의 위치에 파일 추가 (Add file → Upload files)
3. 커밋 메시지 `분류: 한 일` 형식 (예: `데이터: C 주간 특징표 생성 코드 추가`)
4. Pull Request 만들기 → 팀장이 확인 후 병합

### 코드 주석 규칙
- 파일 맨 위 : 무엇을 하는지 한 줄, 입력·출력 파일, 주의할 점
- 함수마다 : 무엇을 하는지 한 줄 (필요하면 두 줄)
- 긴 함수 안 : 단계 구분 주석 (`# 1. ...`, `# 2. ...`)
- 짧고 핵심만, 이모지 쓰지 않음

```python
"""C 운임 예측용 특징·정답 생성 (모델 학습 없음)

입력: inputs/routes.csv
출력: inputs/forecast_features.csv
주의: forecast_models.py가 이 파일을 불러 쓰므로 같은 폴더에 둠
"""

def build(delay=1):
    """예측 시점별 특징과 28일 뒤 정답을 만든다."""
    # 1. 노선 운임으로 EUMED 계산
    ...
```


## 박수용 — C 외부시장 최종 제출

담당: 국제운임·통항 데이터 전처리, 시장상태 분석, 운임 예측모델 개발·평가,
통계 검증·재현성, C 최종 HTML 시각화. 웹서비스 개발은 담당 범위에 포함하지 않습니다.
이 절은 C 단독 실행 안내이며, 위 팀 공통 데이터 준비·역할·협업 규칙은 유지합니다.

### 제출 코드와 입력자료

- `preprocessing/c_external/`: KCCI, SCFI·CCFI, PortWatch 정제·가용시점 정렬.
- `analysis/c_external/regime/`: 기존 v4.1 설명용 9상태·구간·전환·통항 비교.
- `analysis/c_external/forecast/`: 기존 v5.1/R1 EUMED 28일 예측 11사양과 채택 민감도.
- `research/`: C 단독 실행기, 입력·누수·계산 검증, CSV 대조, 필수 단위 테스트.
- 실제 관측자료·결과 CSV·PDF·ZIP·키는 추가하지 않습니다. JSON 두 manifest는
  **파일 식별자·SHA·대조 규칙만** 포함하며 관측 데이터가 아닙니다.

팀 ZIP은 표준 결과 전달본으로, 전체 원자료·학습 입력을 대신하지 않습니다.
C 재현에는 별도 승인받은 원 입력 스냅숏을 `_local/work/`에 준비해야 합니다.
정확한 상대경로·바이트·SHA·생성 단계는
`research/REPRODUCTION_MANIFEST.json`의 C 입력 34개를 따릅니다.
그중 5개는 전처리/특징 생성 결과이며 15개는 원 설계 잠금 검증용입니다.

```text
_local/work/
├── regime/inputs/   # kcci_canonical.csv, kcci_original.xls,
│                   # portwatch_canonical.csv, portwatch_raw_records.csv,
│                   # selected_cases.csv, raw/의 SCFI·CCFI XLS 3개
└── forecast/
    ├── RESEARCH_DESIGN.md
    ├── inputs/     # routes.csv, weekly_indices.csv, fx_daily.csv,
    │              # brent_daily.csv, v4_information_lookup.json 등 계약 파일
    └── audit/      # 원 잠금 쌍 및 실행 후 port_amendment.json
```

검증된 기준 결과는 별도 `_local/reference/`에 manifest의 `output` 상대경로대로 둡니다.
ZIP에서 **SHA가 일치하는** 입력만 가져오려면 다음 보조 명령을 사용할 수 있습니다.
이 명령이 출력하는 부족 입력을 별도로 받아야 하며 빈 파일·유사 파일로 대체하지 않습니다.

```powershell
.venv-c/Scripts/python.exe -m research.import_team_data <팀공유ZIP경로> --work-dir _local/work
```

### Python 설치와 실행 (저장소 루트, PowerShell)

전처리·시장상태는 Python 3.13, 예측은 Python 3.12를 분리합니다.
기존 수치 환경을 고정하며 `-O` 최적화는 사용하지 않습니다.

```powershell
py -3.13 -m venv .venv-c
.venv-c/Scripts/python.exe -m pip install -r research/requirements.txt
py -3.12 -m venv .venv-c-forecast
.venv-c-forecast/Scripts/python.exe -m pip install -r analysis/c_external/forecast/requirements.txt

.venv-c/Scripts/python.exe -m research.run verify-inputs --work-dir _local/work --phase delivered
.venv-c/Scripts/python.exe -m research.run c-preprocess --work-dir _local/work
.venv-c/Scripts/python.exe -m research.run c-regime --work-dir _local/work
.venv-c-forecast/Scripts/python.exe -m research.run c-features --work-dir _local/work
```

**원 설계 잠금 쌍** `forecast/audit/design_lock.json`과
`implementation_amendment.json`을 모두 받은 경우에만 다음을 실행합니다.
`--work-dir`를 바꾸면 아래 확인 경로도 같은 위치로 바꿉니다.
하나만 있으면 입력 누락 오류이며, 둘 다 없는 새 로컬 잠금은 원 잠금 재현으로 인정하지 않습니다.

```powershell
if ((Test-Path '_local/work/forecast/audit/design_lock.json') -and
    (Test-Path '_local/work/forecast/audit/implementation_amendment.json')) {
    .venv-c-forecast/Scripts/python.exe -m research.prepare_lock --work-dir _local/work
}
.venv-c-forecast/Scripts/python.exe -m research.run c-fit --work-dir _local/work
.venv-c-forecast/Scripts/python.exe -m research.run c-evaluate --work-dir _local/work
.venv-c/Scripts/python.exe -m research.run verify-inputs --work-dir _local/work --phase generated
.venv-c/Scripts/python.exe -m research.run validate --work-dir _local/work
.venv-c/Scripts/python.exe -m research.run compare --work-dir _local/work --reference-dir _local/reference

.venv-c/Scripts/python.exe -m unittest discover -s research/tests -p test_research.py
.venv-c/Scripts/python.exe -m unittest discover -s research/tests -p test_guards.py
.venv-c-forecast/Scripts/python.exe -m unittest discover -s research/tests -p test_forecast.py
.venv-c/Scripts/python.exe -m research.check_package
```

출력: `_local/work/regime/inputs/`(정제·특징), `regime/analysis/`(상태·구간·전환),
`forecast/inputs/`(예측 특징), `forecast/results/`(예측·평가·통계·민감도),
`forecast/audit/`(잠금·진단), `forecast/dashboard/`(요약).
검증 상태는 work-dir의 `input_verification_c_*.json`, `validation_c.json`,
`comparison_c.json`에 남으며 오류 시 이전 PASS를 FAIL로 교체합니다.

### 기준 결과와 한계

완전입력 192개, 설명용 9상태, 연속 62구간, 유효 53전환을 유지합니다.
EUMED=(2×유럽+지중해)/3, 목표는 달력 28일 후 **100×로그변화**입니다.
후향 주평가 80원점×11사양에서 Ridge MAE 약 14.349, Naive 약 16.455,
Ridge 방향 정확도 73.75%이며 여러 비교를 보정한 뒤 우월성은 확증되지 않았습니다.
개발 시 고정된 사양·임계값·훈련 성숙 조건·bootstrap/HAC/Holm 절차를 변경하지 않습니다.
단순 로그변화와 100×로그변화, 실제 운임 수준과 회사 계약운임을 구분합니다.
등록일+1일 가용일(민감도 +8일)은 연구 가정이며 당시 빈티지는 미검증입니다.
시장상태는 인과적 위험등급이 아니며 후향 예측을 미래 성능·회사 이익 예측으로 해석하지 않습니다.
연구 상태는 `CONDITIONAL_REVIEW`입니다.

### C 최종 HTML과 이전 개발 PR

ABCD 통합 제출본에 채택된 C 개별 완성본은 **`C_dashboard.html`**입니다.
시장 변화·운임/통항·같은 상태 비교·예측 신뢰도와 출처/검산을 담습니다.
현재 파일에는 연구 관측 JSON과 전체 보고서 PDF가 내장되어 있습니다.
공개 재배포 권한이 확인되지 않았고 팀은 데이터 미업로드 정책을 사용하므로
**이 PR에 HTML·내장 데이터·PDF를 업로드하지 않습니다.**
담당자 박수용에게 승인된 별도 제출파일을 받아 Chrome/Edge에서 더블클릭합니다.
수신자는 파일의 이용조건을 확인해야 하며 HTML의 데이터를 추출·재공개하지 않습니다.
Git clone만으로 비공개 완성 HTML이나 원자료가 생기지는 않습니다.

PR #3은 C 분석 코드 제출용입니다. A·교차분석·HTML 생성기는 이번 변경에서 제외하고
main의 팀원 코드는 유지합니다. 이전 React 대시보드 PR #2는 최종 제출 범위에서 제외하며
PR #3과 함께 중복 병합하지 않습니다. `web/`·`db/`·Vercel 설정은 변경하지 않습니다.
