# A 회사 전처리

> 코드는 담당자가 Pull Request로 추가할 예정 (아래는 추가할 파일과 구성 안내)

이전 작업 폴더의 재무패널·공시 원문을 A 분석용 입력 폴더로 모으는 코드

## 코드
- `a_prepare.py` : 재무패널·비교군 선정 결과·공시 원문 HTML을 `A/inputs`, `A/sources`로 복사하고 복사 기록 저장 (1회 실행)
- `a_inspect_inputs.py` : 공시 원문에서 사업 내용 문장을 출력해 사업 분류를 눈으로 확인 (결과 파일 없음)

## 다음 단계
- 재무지표 계산부터는 `analysis/a_company/a_build.py`
- `a_build.py`는 그림·보고서 코드를 불러 쓰므로 분석 폴더에 둠

## 원자료
- DART 사업·분기보고서 (태웅로직스 및 비교기업), FY2020~2025, 2026년 3분기
- 공시 원문 HTML·XLS는 용량 때문에 포함하지 않음 (출처 목록: `data/06_SUPPORT_REFERENCE/source_lineage/A/`)
- 정리된 재무패널은 `data/01_A_COMPANY/core/financial_panel.csv`
