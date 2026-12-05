# A 기업 재무진단

실행·환경·비공개 입력 계약은 [대표 README](../../README.md)를 따릅니다. 저장소 루트에서 `research.run a-analyze`를 실행하며 그 전에 `a-legacy → a-dart → a-preprocess → a-metrics`가 필요합니다.

- `decompose.py`: 총이익·영업이익 감소, 사업표, 직접6사 원가·마진 비교, 채권·현금흐름.
- `financial_extra.py`: 사업표·비용·CFO 보강 계산과 원문 행 연결.
- `peer_notes.py`: 기존 판본·비교 한계 주석.
- `validation/financial_validate.py`, `source_cells.py`: 원문·재무 항등식·252셀 대조.

출력은 작업 루트의 `a_company` 안에 있습니다. 최초 원문에서 확대기업 전체 110행 채택 입력의 자동 조립은 미포함입니다. TEU·채권 경과기간·차입/이자·한솔 추가값의 검증 범위를 자동 확대하지 않습니다. 사업표·연결·FY·M9을 구분합니다. 종합 가설 근거표는 이 코드에서 새로 만들지 않습니다.
