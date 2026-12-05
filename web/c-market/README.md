# C Market Desk V2

2026-11-30 메뉴 연동: 다섯 번째 **교차분석 · 검토**에서 기존 CrossReview 시안을 앱 안에서 탐색합니다. 예측 신뢰도 하단에서도 진입하고 C 시장 변화로 돌아갈 수 있습니다. 내용은 **검토 시안 · 팀 승인 전**, 연구는 `CONDITIONAL_REVIEW`입니다. [실제 변경·검증·실행 안내](C_CROSS_MENU_INTEGRATION.md). 별도 `cross-review.html` 진입점도 유지합니다. 교차자료는 `scripts/import_cross_analysis.py --team-data <팀 인계본 경로>`로 가져오며, 자료가 없어도 기존 C 분석은 동작합니다.

태웅로직스 캡스톤의 국제 물류시장 분석 모듈입니다. 보관된 실제 연구 자료로 시장 변화, 항로별 차이, 통항환경, 같은 상태의 과거 사례, 예측의 실패와 불확실성을 탐색합니다. 오늘의 실시간 시장 서비스는 아닙니다.

[실행 안내](C_DASHBOARD_README.md) · [기존 화면과 비교](C_V2_BEFORE_AFTER.md) · [팀 통합](C_V2_TEAM_INTEGRATION_GUIDE.md) · [최종 QA](C_V2_FINAL_QA_STATUS.md) · [상세 완료보고](C_V2_FINAL_REPORT.md)

공개 Git에는 소스·테스트·방법 문서와 자체 연구의 최소 집계 통계만 포함합니다. 실자료와 동결 빌드는 팀 내부 ZIP으로 전달합니다. 지수·통항 자료의 외부 재배포 권한을 승인하는 패키지가 아닙니다. 원연구의 `CONDITIONAL_REVIEW` 상태를 유지합니다.
