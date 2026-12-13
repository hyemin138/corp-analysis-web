# A 회사

영업이익 감소는 어디서 생겼나 (담당 : 김승범·이예진)

## 분석 내용
- 영업이익 감소 분해 (총이익 대칭분해, 사업부문 구성효과)
- 종합물류 수익성
- 직접 비교기업 6개사와 재무지표 비교 (태웅은 비교군 중앙값에서 제외)
- 매출채권·충당금·영업현금흐름 분석

## 파일 구성
### 팀 데이터 재현용 (실행 진입점)
| 파일 | 기능 |
|---|---|
| `reproduce_a.py` | 팀 공유 CSV로 보고서 v3의 핵심 수치 재계산·검증 |

- 기존 결과를 재현하기 위해 새로 정리한 코드이며, 최초 연구에 사용한 원본으로 주장하지 않음

### 기존 연구 코드 (원본 기반, 별도 입력 필요)
| 파일 | 기능 |
|---|---|
| `a_build.py` | 재무지표·비교군 통계·순위·회계분해·근거 목록 |
| `a_figures.py` | 분석 그림 10종 및 그림별 데이터 |
| `a_report.py` | 기존 A 연구 Markdown 보고서 생성 |
| `deep_reference/build.py` | 총이익 대칭분해, 부문·경쟁사·채권 |
| `deep_reference/financial_extra.py` | 부문 구성효과 및 CFO 주석 분석 |
| `deep_reference/financial_validate.py` | 원문 대조와 현금흐름 항등식 검증 |
| `a_validate.py`, `a_editorial_verify.py` | 이전 연구의 테스트·편집 전후 해시 검사 |

- 원본 출처 : 팀 ZIP `06_SUPPORT_REFERENCE/code/source_reference/A/`, `06_SUPPORT_REFERENCE/code/deep_reference/`
- 원본의 산식·모델과 기존 연구 흐름은 보존하고, 함수 설명과 로컬 작업 경로만 정리함

## 사용 데이터
### 재현용 (`reproduce_a.py`)
| 입력 (data 기준) | 활용 |
|---|---|
| `01_A_COMPANY/core/financial_panel.csv` | 연결 재무지표 및 9개월 현금흐름 |
| `01_A_COMPANY/core/company_groups.csv` | 직접 비교기업 분류 |
| `01_A_COMPANY/analysis_results/accounting_bridge.csv` | 기존 회계분해와 대조 |
| `01_A_COMPANY/analysis_results/deep/A_SEGMENT_PROFITABILITY.csv` | 사업표 매출·원가·마진 |
| `01_A_COMPANY/analysis_results/deep/A_BAD_DEBT_WORKING_CAPITAL.csv` | 채권·충당금·현금흐름 주석 추출값 |

- 결과 : `data/a_reproduction/`의 `verification.csv`, `peer_comparison.csv`, `receivables.csv`

### 기존 연구 코드
- 기존 A 분석 : `data/a_legacy/A/inputs`, `A/sources`의 원자료와 분류 JSON·원문 HTML 등
- 심층 분석 : `data/a_deep_legacy/inputs`, `sources`

## 실행
### 재현용
- Python 3.12 이상, 패키지는 `requirements.txt` (재현용은 pandas만 사용)
- 팀 공유 ZIP의 `TAEWOONG_TEAM_DATA_FINAL/` **내부 내용**을 저장소 루트의 `data/`에 풀기 (원본 파일은 수정하지 않음)

```powershell
python -m pip install -r analysis/a_company/requirements.txt
python analysis/a_company/reproduce_a.py
```

- 데이터가 다른 위치에 있으면 `--data`, 출력 위치를 바꾸려면 `--output` 지정
- 보고서 v3의 핵심 표시값과 팀 CSV를 이용한 재계산 33건 모두 통과 (분해는 원 단위로 확인, 표시값은 반올림 오차 허용)

### 기존 연구 코드
- 원본 경로를 복원한 경우 `preprocessing/a_company/a_prepare.py` → `a_build.py`, 별도로 `deep_reference/build.py` → `deep_reference/financial_validate.py` 순서로 실행 (각 build 안에서 후속 모듈 호출)
- 필요 패키지 : `requirements.txt` (numpy·pandas·lxml·matplotlib), `a_figures.py`는 맑은 고딕 글꼴도 필요
- 기존 테스트와 편집 전 백업이 팀 ZIP에 없어 `a_validate.py`·`a_editorial_verify.py`는 현재 ZIP만으로 재실행할 수 없음
- 현재 패키지에서 전체 원문 재생성은 검증하지 않음

## 출처와 해석 주의
- 출처 : 최종 연구보고서 v3 (2026.12) pp.8–12, 21–22, 29–30, DART 연결 재무제표 및 사업표·채권·현금흐름 주석
- 실제 원문 신규 대사와 최신 공시 재수집은 수행하지 않음
- 2026년 9월 외부 집계 참고값과 신규 차입 관련 원문 대조는 보고서 v3의 한계를 유지
- 총채권 기준 회수일수 근사와 실제 외상매출 기반 DSO를 구분함
- 실제 고객·노선별 인과 효과를 확정하는 분석은 아님
- 데이터, 보고서, 산출 CSV는 저장소에 포함하지 않음
