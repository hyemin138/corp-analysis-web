# C Market Desk V2

2026-11-30 연구 연결 개정: [전체 흐름](ABC_DASHBOARD_STORYLINE.md) · [실제 C 수정](C_DASHBOARD_STORY_INTEGRATION.md) · [팀 결정사항](TEAM_INTEGRATION_DECISIONS.md) · [새 검수 상태](C_STORY_INDEPENDENT_QA.md). 별도 `cross-review.html`은 팀 검토용 시안이며 정식 C 메뉴·화면 위치·담당이 승인된 기능이 아닙니다. 내부 교차자료는 `scripts/import_cross_analysis.py --team-data <팀 인계본 경로>`로 연결합니다. 메인 C는 교차자료 없이도 동작합니다.

태웅로직스 캡스톤의 국제 물류시장 분석 모듈입니다. 보관된 실제 연구 자료로 시장 변화, 항로별 차이, 통항환경, 같은 상태의 과거 사례, 예측의 실패와 불확실성을 탐색합니다. 오늘의 실시간 시장 서비스는 아닙니다.

[실행 안내](C_DASHBOARD_README.md) · [기존 화면과 비교](C_V2_BEFORE_AFTER.md) · [팀 통합](C_V2_TEAM_INTEGRATION_GUIDE.md) · [최종 QA](C_V2_FINAL_QA_STATUS.md) · [상세 완료보고](C_V2_FINAL_REPORT.md)

공개 Git에는 소스·테스트·방법 문서와 자체 연구의 최소 집계 통계만 포함합니다. 실자료와 동결 빌드는 팀 내부 ZIP으로 전달합니다. 지수·통항 자료의 외부 재배포 권한을 승인하는 패키지가 아닙니다. 원연구의 `CONDITIONAL_REVIEW` 상태를 유지합니다.
