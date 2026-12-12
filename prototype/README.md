# prototype

웹 브리핑보드 HTML 시안 (참고용, 배포하지 않음)

## 파일 구성
| 파일 | 내용 |
|---|---|
| `a_company.html`  | A 회사 화면 |
| `b_customer.html` | B 고객산업 화면 (통합본에서 B만 분리, 단독 실행) |
| `c_external.html` | C 외부시장 단독 화면 (팀 공유 HTML/JSON을 로컬에서 불러오기) |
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

## c_external.html
- 시장 변화, 운임·통항 탐색, 같은 상태 비교, 예측 신뢰도의 4개 분석을 한 페이지에서 제공
- `integrated.html`의 C 화면을 분리했으며, 기존 C 실행 번들과 차트·필터·계산은 그대로 유지
- HTML을 내려받아 Chrome/Edge에서 열고 **팀 공유 HTML 또는 C 시장 JSON 선택**으로 자료 불러오기
- 기존 최종 통합 HTML, `C_dashboard.html`, `market.json` 또는 `{"market": ...}` 형태의 JSON을 지원 (`c-market-desk/1.0` 스키마)
- 공개 파일에는 관측자료·PDF를 넣지 않음. 선택한 파일 중 `market`만 브라우저 메모리에서 읽으며 서버 전송이나 원자료 저장은 하지 않음
- 로컬 저장소에는 기존 화면의 날짜·항로 등 탐색 설정만 남음. 다른 자료를 열려면 상단 **자료 다시 선택** 사용
- A·B·D 페이지 이동과 교차분석 화면은 제공하지 않으며, 출처 및 포함 라이브러리의 이용조건 고지는 유지
- 배포 웹사이트와는 별도의 참고용 시안이며, 기존 연구 스냅샷을 보여 줌 (실시간 데이터나 신규 예측 아님)

## integrated.html
- A·B·C·D 화면을 하나로 통합한 HTML
- 최종 연구보고서 v3 기준 KPI 반영
- 전략별 기대효과 시뮬레이션 및 페이지 이동 기능 제공
- 연구보고서 PDF와 재배포 권한 미확인 원자료는 제외
- C 화면은 기존 팀 공유 HTML을 불러와 실행
