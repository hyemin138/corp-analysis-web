# A 회사 전처리

태웅로직스 공시 원문 수집·계정 정제·품질검사. 기존 Track2 B 수집기는 당시 담당 구분이며 현재 B 고객산업 분석과는 다르다.

## 코드와 실행 순서
| 파일 | 기능 |
|---|---|
| `collector.py` | OpenDART 공시 목록·원문 ZIP 수집, 해시 검증, 표 추출 |
| `refine_track2_b.py` | P0 판관비·대손상각비·매출채권 정제 |
| `refine_track2_b_p1.py` | P1 연간 사업부문·TEU·운송매입 정제 |
| `complete_track2_b.py` | P2 채권 경과기간·충당률·품질검사 |
| `tests/` | 합성 입력을 이용한 수집·정제 오프라인 테스트 |
| `configs/` | 계정 정의와 빈 합계 대조 양식 |
| `a_prepare.py`, `a_inspect_inputs.py` | 기존 A 연구 원문·입력 정리 및 사업 분류 확인 (참고용 원본) |

Python 3.10 이상, 수집기는 표준 라이브러리만 사용한다. 저장소 루트에서 실행한다. 기본 작업 경로는 `data/dart/`이며 `--root`로 지정할 수 있다. Git에 원자료·인증키를 올리지 않는다.

```powershell
python preprocessing/a_company/collector.py init
$env:DART_API_KEY="발급받은키"
python preprocessing/a_company/collector.py discover --freeze 20261110
python preprocessing/a_company/collector.py collect --pilot --dry-run
python preprocessing/a_company/collector.py collect --pilot
python preprocessing/a_company/collector.py validate
python preprocessing/a_company/collector.py extract
```

파일럿의 공시·연결 범위·단위·버전을 확인한 후 전체 수집을 진행한다. 실제 API 호출이 발생한다.

```powershell
python preprocessing/a_company/collector.py collect --all --dry-run
python preprocessing/a_company/collector.py collect --all
python preprocessing/a_company/collector.py validate
python preprocessing/a_company/collector.py extract
python preprocessing/a_company/refine_track2_b.py --verify-raw
python preprocessing/a_company/refine_track2_b_p1.py --verify-raw
python preprocessing/a_company/complete_track2_b.py --verify-raw
```

- 원본 및 추출 표: `data/dart/data/raw/`, `data/dart/data/interim/tables.json`
- 정제 결과: `data/dart/reports/p0_full/`, `p1_annual/`, `b_remaining/`
- 원문 해시 대조 및 수동 검수: `inspect TABLE_ID`, `prepare-review TABLE_ID`, `export`, `reconcile` 명령 참고 (`--help`).
- 로컬 `.env`를 사용할 경우 `.env.example`을 `data/dart/.env`로 복사하고 키를 입력한다.

## 테스트
```powershell
cd preprocessing/a_company
python -B -m unittest discover -s tests -v
```
29개 테스트 통과. 일부 SQLite 연결 종료 경고가 발생했으며 API 실제 재수집이나 공시 전수 대사를 실행한 것은 아니다.

## 기존 연구용 코드
`a_prepare.py`, `a_inspect_inputs.py`는 팀 공유 ZIP의 `06_SUPPORT_REFERENCE/code/source_reference/A/`에서 가져왔다. 예전 연구 폴더(`data/taewoong_ac_cluster_v2/`, `data/taewoong_business_market_rootcause/`, `data/taewoong_global_peer_case_study/`) 및 별도 보관 공시 HTML을 요구한다. 원래 입력이 없으면 실행하지 않는다. 팀 공유 CSV로 핵심 수치를 재현하려면 `analysis/a_company/reproduce_a.py`를 사용한다.

## 범위와 출처
- 수집기 원본: `Track2_DART_GitHub_업로드용_최종보완.zip` (2026-11-12 인계본). 대상 회계기간 2020Q1~2026Q2. 기존 알고리즘을 유지하고 함수 설명·로컬 경로를 정리했다.
- [OpenDART](https://opendart.fss.or.kr/), 태웅로직스 정기공시 및 재무주석.
- 최종 A 분석의 2026Q3 및 경쟁사 자료 전체를 이 수집기가 생성하는 것은 아니다. 팀 공유 `data/01_A_COMPANY/core/financial_panel.csv`는 별도의 정리된 입력이다. 이전 인계본의 결과 CSV·엑셀·검토 증빙과 이를 전제로 한 스냅샷 검산기는 공개 패키지에서 제외했다.
