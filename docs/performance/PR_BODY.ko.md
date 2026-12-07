A·B·C·D 메뉴를 바꿀 때마다 같은 12.5MB 통합 HTML을 다시 받아 파싱하고 차트를 초기화하던 문제를 개선합니다. 분석 전용 공유 레이아웃에서 iframe 하나를 유지하고, 보고서 내부 이동을 검증된 동일 출처 메시지와 Next Router로 연결합니다. 분석 그룹을 나가거나 로그아웃하면 문서를 해제하며 기존 서버 인증과 no-store 보안 헤더는 유지합니다.

로컬 동일 프로덕션 빌드에서 각 전환 10회 측정한 중앙값은 A→B 499→150ms(70.0%), B→C 732→425ms(41.9%), C→D 446→142ms(68.1%), D→A 866→720ms(16.8%)입니다. 문서·활성 섹션·C canvas 존재, CSS 애니메이션 종료 및 계측 대상 Canvas2D 호출 100ms 정지를 이용한 근사 준비 시점이며 모든 차트·지연 렌더 완료를 보장하지 않습니다. 메인→A는 853→850ms로 실질적인 개선이 없습니다. 보고서 요청 50→10회, 압축 본문 전송량 129.09→25.81MB로 줄었습니다. 전체 초기 JS 크기나 운영 개선율은 이 수치에 해당하지 않습니다.

보고서에서는 이동 연결 스크립트를 제외한 HTML·CSS·계산·연구 JSON·PDF가 원본과 동일합니다. Chrome·Edge의 세 PC 해상도에서 회귀 검사 52개를 통과했고, 기존 인증 테스트 4개·이동 검증 2개·lint·프로덕션 빌드를 통과했습니다. 상세 표본과 제한은 [성능 보고서](https://github.com/hyemin138/corp-analysis-web/blob/feat/web-performance-optimization/docs/performance/REPORT.ko.md), [통합 증빙](https://github.com/hyemin138/corp-analysis-web/blob/feat/web-performance-optimization/docs/performance/evidence.json)에 있습니다.

운영 사이트도 승인된 계정으로 읽기 전용 진단했으나 개선본은 배포하지 않았습니다. Supabase 관리자 검증·실제 회원 관리 작업·운영 배포 후 성능 검증은 별도입니다. 기존 PR #2·#3 및 연구 결과를 변경하지 않습니다. Research Editor는 수치 일치와 필수 P2 문구 수정의 해소를 재검토했고 새로운 필수 문제는 없습니다. Vera 코드 QA는 대기 중입니다.
