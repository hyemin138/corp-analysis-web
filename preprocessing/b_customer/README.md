# B 고객산업 전처리

관세청 석유화학(PE·PP) 수출입 통계 수집·정제와 태웅 종합물류 분기 마진 복원

## 코드 (실행 순서, 보고서 부록 A와 같음)
1. `customs_trade.py` : 관세청 API로 HS 3종 국가별 월별 수출입 수집 (인증키 필요)
2. `clean_trade_b.py` : 원 응답 정제 (총계 행 분리, 수출·수입 행 분리, 단가 계산, 품질 점검)
3. `build_taewoong_margin.py` : DART 분기·반기·사업보고서 PDF에서 종합물류 단일분기 매출총이익률 복원
4. `build_b_quarterly.py` : 수출 분기 합산·집중도·전년 대비 변화와 마진 결합
5. `build_country_region_map.py` : 국가 → 지역 매핑 (지역 분석용)

이후 분석은 `analysis/b_customer/`

## 결과 데이터 (코드 안 파일명 → 팀 공유 데이터)
| 코드 출력 | 팀 공유 데이터 |
|---|---|
| `trade_hs_country_month.csv` (수집 원본) | `data/02_B_INDUSTRY/core/trade_raw.csv` |
| `output/trade_hs_country_month.csv` (정제) | `data/02_B_INDUSTRY/core/trade_country_product_month.csv` |
| `output/trade_qa_report.json` (정제 품질 점검 기록) | 없음 (실행 시 생성) |
| `taewoong_general_logistics_margin_quarterly.csv` | `data/02_B_INDUSTRY/core/segment_margin_quarterly.csv` |
| `output/b_quarterly_trade_margin.csv` | `data/02_B_INDUSTRY/core/quarterly_trade_margin.csv` |
| `country_region_map.csv` | `data/02_B_INDUSTRY/core/country_region_map.csv` |

## 실행 전 준비
- 패키지 설치 : Python 3.12 이상, `pip install -r requirements.txt` (pandas·numpy·requests·pdfplumber)
- `customs_trade.py`는 공공데이터포털 인증키를 환경변수 `DATA_GO_KR_KEY`에서 읽음 (파일에 키를 쓰지 않음)
  - Windows 명령 프롬프트 : `set DATA_GO_KR_KEY=발급받은키` 후 같은 창에서 `python customs_trade.py`
  - PowerShell : `$env:DATA_GO_KR_KEY="발급받은키"`
  - macOS·Linux : `export DATA_GO_KR_KEY=발급받은키`
- 새로 수집했다면 `clean_trade_b.py`의 `DOWNLOADED_AT`을 수집한 날짜로 변경
- `build_taewoong_margin.py`는 같은 폴더의 `dart_pdfs/`에 DART 보고서 PDF가 있어야 함 (저장소에는 없음)
  - 태웅로직스 2023.1분기~2026.3분기 분기·반기·사업보고서 15개, DART에서 내려받기
- B 코드는 모든 파일이 한 폴더에 있다고 가정함 (`analysis/b_customer/` 코드와 같은 폴더에 두고 실행)

## 실행 확인
- 팀 공유 원본(`trade_raw.csv`, `segment_margin_quarterly.csv`)으로 2·4·5단계를 실행한 결과가 `data/02_B_INDUSTRY/core/`의 정제·분기·지역 파일과 일치 (참/거짓 표기의 대소문자만 다름)
- 1단계(관세청 API 인증키)와 3단계(DART PDF 15개)는 별도 입력이 필요

## 참고
- 관세청 수출입무역통계, HS 390110·390120·390210, 2019-01~2026-10 월별 (2026-11-23 수집)

