# 분석 코드

전처리 → 분석 → 결과 대조의 실행 순서·두 Python 환경·데이터 준비는 [대표 README](../README.md)를 따릅니다. A·C는 개인 절대경로를 수정하지 않고 저장소 루트의 `python -B -m research.run <단계> --work-dir <입출력 루트>`로 실행합니다.

- `a_company`: `decompose.py`, `financial_extra.py`, `peer_notes.py`, `validation/`. A 연결/FY/M9·사업표·직접6사·채권/CFO 분석.
- `b_customer`: 기존 팀원 B 코드·안내를 유지합니다. 같은 폴더 입력 배치 방식은 B README 참조.
- `c_external/regime/engine.py`: 9개 설명 상태·구간·전환·민감도.
- `c_external/forecast`: 기존 특징·11모델·통계 평가. 입력 스냅숏과 설계 잠금이 필요합니다.
- `abc_cross`, `d_strategy`: 기존 팀 문서 영역. 이번 A·C 재현에 교차 구현·새 D 모델을 추가하지 않습니다.

학습 표준화는 각 훈련 구간에서 수행합니다. A·C 출력은 `_local/work` 아래에 생기며 팀 ZIP 표준 경로로 직접 덮어쓰지 않습니다. DB 적재는 후속 팀 통합입니다.
