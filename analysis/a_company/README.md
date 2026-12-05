# A 회사

> 코드는 담당자가 Pull Request로 추가할 예정 (아래는 추가할 파일과 구성 안내)

영업이익 감소는 어디서 생겼나

## 분석 내용
- 영업이익 감소 분해 (총이익 −139.60억, 대손 −114.92억, 기타 판관비 −131.20억)
- 매출총이익 대칭분해, 종합물류 사업표·TEU당 총이익
- 직접 비교기업 6개사와 영업이익률 변화 비교
- 매출채권·손실충당금, 차입·현금흐름

## 파일 구성 (실행 순서)
1. `a_build.py` : 재무지표 계산 → 비교군 통계·순위 → 영업이익 회계 분해 → 공시 근거 목록, 끝에서 아래 두 파일 호출
   - `a_figures.py` : 그림 10종 (맑은 고딕 글꼴 필요)
   - `a_report.py` : 보고서 7종 (md)
2. `deep_reference/build.py` → `financial_extra.py` → `financial_validate.py` : 심층 회계 분석 (총이익 분해, 사업부문, 비교기업 원가, 9개월 현금흐름 검증)
3. `a_validate.py`, `a_editorial_verify.py` : 결과 검증 (테스트 폴더·수정 전 백업이 있어야 실행됨)

- `a_build.py`, `a_figures.py`, `a_report.py`는 서로 불러 쓰므로 같은 폴더에 둠

## 사용 데이터
| 코드 안 파일명 | 팀 공유 데이터 |
|---|---|
| `A/inputs/financial_panel.csv` (입력) | `data/01_A_COMPANY/core/financial_panel.csv` |
| `A/peer_groups.csv` | `data/01_A_COMPANY/core/company_groups.csv` |
| `A/group_statistics.csv`, `relative_position.csv`, `accounting_bridge.csv` | `data/01_A_COMPANY/analysis_results/` 같은 이름 |
| `A_GROSS_PROFIT_DECOMPOSITION.csv` 등 심층 4종 | `data/01_A_COMPANY/analysis_results/deep/` 같은 이름 |

- `deep/A_B_C_EVIDENCE_REVIEW.csv`, `HYPOTHESIS_EVIDENCE_MATRIX.csv`는 이 코드로 만들어지지 않음 (A·B·C 근거 종합표로 따로 작성됨)
