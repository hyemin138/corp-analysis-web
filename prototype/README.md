# prototype

웹 브리핑보드 HTML 시안 (참고용, 배포하지 않음)

## 파일 구성
| 파일 | 내용 |
|---|---|
| `a_company.html`  | A 회사 화면 |
| `b_customer.html` | B 고객산업 화면 (통합본에서 B만 분리, 단독 실행) |
| `c_external.html` (추가 예정) | C 외부환경 화면 |
| `integrated.html` | A·B·C·D 통합본 (D 경영전략 화면은 통합본에만 있음) |

## 용도
- 담당자별로 A·B·C·D 화면을 HTML로 먼저 만들고 하나로 통합한 시안
- `web/`(React)을 만들 때 화면 구성·문구·그래프의 기준으로 사용

## 화면으로 보기
- GitHub에서는 HTML이 코드로 보임 (정상)
- 파일을 열고 오른쪽 위 다운로드(Download raw file) → 받은 파일을 더블클릭하면 브라우저에서 열림 (인터넷 연결 불필요)
- 바로 보기 : https://raw.githack.com/hyemin138/corp-analysis-web/main/prototype/b_customer.html

## b_customer.html
- 화면에 쓰는 데이터는 파일 안에 들어 있음 (`analysis/b_customer/` 결과와 같은 값)
- 상단 메뉴의 A·C·D 탭은 흐리게 표시만 하고 눌러도 이동하지 않음, 하단 이동 버튼은 뺌
- 출처와 검산의 연구보고서는 파일에 넣지 않고 이름만 표기

## a_company.html
- A 회사 재무진단 화면을 분리한 단독 실행용 HTML
- 수익성, 경쟁사 비교, 매출채권 및 현금흐름 분석 결과를 제공
- B·C·D 메뉴는 비활성화

## integrated.html
- A·B·C·D 화면을 하나로 통합한 HTML
- 최종 연구보고서 v3 기준 KPI 반영
- 전략별 기대효과 시뮬레이션 및 페이지 이동 기능 제공
- 연구보고서 PDF와 재배포 권한 미확인 원자료는 제외
- C 화면은 기존 팀 공유 HTML을 불러와 실행
