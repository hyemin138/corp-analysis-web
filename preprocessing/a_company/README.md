# A 회사 전처리

태웅로직스 공시 원문 수집·계정 정제·품질검사 (담당 : 김승범·이예진)

## 하는 일
- OpenDART 공시 목록·원문 수집과 해시 검증, 표 추출
- P0 분기 계정(판관비·대손상각비·매출채권) 정제
- P1 연간 사업부문·TEU·운송매입 정제
- P2 채권 경과기간·충당률·판관비 품질검사

## 파일 구성 (실행 순서)
| 파일 | 기능 | 결과 (`data/dart/` 기준) |
|---|---|---|
| `collector.py` | OpenDART 공시 목록·원문 ZIP 수집, 해시 검증, 표 추출 | `data/raw/`, `data/interim/tables.json` |
| `refine_p0_accounts.py` | P0 판관비·대손상각비·매출채권 정제 | `reports/p0_full/` |
| `refine_p1_annual.py` | P1 연간 사업부문·TEU·운송매입 정제 | `reports/p1_annual/` |
| `refine_p2_receivables.py` | P2 채권 경과기간·충당률·품질검사 | `reports/p2_receivables/` |
| `tests/` | 합성 입력을 이용한 수집·정제 오프라인 테스트 | |
| `configs/` | 계정 정의와 빈 합계 대조 양식 | |
| `a_prepare.py`, `a_inspect_inputs.py` | 기존 A 연구 원문·입력 정리 및 사업 분류 확인 (참고용 원본, 아래 「기존 연구용 코드」) | |

## 실행 (저장소 루트, PowerShell)
- Python 3.10 이상, 수집기는 표준 라이브러리만 사용
- 기본 작업 경로는 `data/dart/`, `--root`로 변경 가능
- Git에 원자료·인증키를 올리지 않음
- 로컬 `.env`를 사용할 경우 `.env.example`을 `data/dart/.env`로 복사하고 키 입력

**1. 초기화와 파일럿 수집** (실제 API 호출 발생)
```powershell
python preprocessing/a_company/collector.py init
$env:DART_API_KEY="발급받은키"
python preprocessing/a_company/collector.py discover --freeze 20261110
python preprocessing/a_company/collector.py collect --pilot --dry-run
python preprocessing/a_company/collector.py collect --pilot
python preprocessing/a_company/collector.py validate
python preprocessing/a_company/collector.py extract
```

**2. 전체 수집과 정제** (파일럿의 공시·연결 범위·단위·버전 확인 후 진행, 실제 API 호출 발생)
```powershell
python preprocessing/a_company/collector.py collect --all --dry-run
python preprocessing/a_company/collector.py collect --all
python preprocessing/a_company/collector.py validate
python preprocessing/a_company/collector.py extract
python preprocessing/a_company/refine_p0_accounts.py --verify-raw
python preprocessing/a_company/refine_p1_annual.py --verify-raw
python preprocessing/a_company/refine_p2_receivables.py --verify-raw
```

- 원문 해시 대조 및 수동 검수 : `inspect TABLE_ID`, `prepare-review TABLE_ID`, `export`, `reconcile` 명령 참고 (`--help`)

## 테스트
```powershell
cd preprocessing/a_company
python -B -m unittest discover -s tests -v
```
- 29개 테스트 통과
- 일부 SQLite 연결 종료 경고가 발생할 수 있음
- API 실제 재수집이나 공시 전수 대사를 실행한 것은 아님

## 기존 연구용 코드
- `a_prepare.py`, `a_inspect_inputs.py`는 팀 공유 ZIP의 `06_SUPPORT_REFERENCE/code/source_reference/A/`에서 가져옴
- 예전 연구 폴더(`data/taewoong_ac_cluster_v2/`, `data/taewoong_business_market_rootcause/`, `data/taewoong_global_peer_case_study/`)와 별도 보관 공시 HTML이 필요하며, 원래 입력이 없으면 실행하지 않음
- 필요 패키지는 `analysis/a_company/requirements.txt`와 같음 (pandas·lxml)
- 팀 공유 CSV로 핵심 수치를 재현하려면 `analysis/a_company/reproduce_a.py` 사용

## 범위와 출처
- 출처 : [OpenDART](https://opendart.fss.or.kr/), 태웅로직스 정기공시 및 재무주석
- 대상 회계기간 : 2020Q1~2026Q2
- 최종 A 분석의 2026Q3 및 경쟁사 자료 전체를 이 수집기가 생성하는 것은 아님
- 팀 공유 `data/01_A_COMPANY/core/financial_panel.csv`는 별도의 정리된 입력
- 이전 인계본의 결과 CSV·엑셀·검토 증빙과 이를 전제로 한 스냅샷 검산기는 공개 패키지에서 제외

## 코드 원작성자와 정리 이력
- 원 작성 : 김승범 (Track2 DART 수집기, 원본 `Track2_DART_GitHub_업로드용_최종보완.zip`, 2026-11-12 인계본)
- 저장소 반영 : 기존 알고리즘을 유지하고 함수 설명·로컬 경로만 정리
- 파일·폴더 이름 정리 (예전 작업 이름 `track2` 제거, 계산 변경 없음)

| 예전 이름 | 새 이름 |
|---|---|
| `refine_track2_b.py` | `refine_p0_accounts.py` |
| `refine_track2_b_p1.py` | `refine_p1_annual.py` |
| `complete_track2_b.py` | `refine_p2_receivables.py` |
| 결과 폴더 `reports/b_remaining/` | `reports/p2_receivables/` |
| 수집기 요청 이름표(User-Agent) `Track2BCollector` | `TaewoongDartCollector` |

- 코드 정리 : 사용하지 않는 import·변수만 삭제 (테스트 29개 통과)
