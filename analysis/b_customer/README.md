# B 고객산업

주력 화주(석유화학) 수출 변화가 이익률과 연결되나

## 분석 내용
- 한국 PE·PP 수출 중량·단가·금액의 전년 동기 대비 변화와 종합물류 마진 비교
- 반례 확인 (2025Q3 수출중량 증가에도 마진 급락)
- 목적지 지역 구성과 국가 집중도(HHI)

## 파일 구성
- `analyze_b.py` : 분기 수출·마진 분석
- `analyze_b_region.py` : 지역·국가 집중도 분석

## 사용 데이터
- 입력 : `data/02_B_INDUSTRY/core/` (`preprocessing/b_customer/` 결과, 코드 안 `b_quarterly_trade_margin.csv` = `quarterly_trade_margin.csv`, `trade_hs_country_month.csv` = `trade_country_product_month.csv`)
- 결과 : `data/02_B_INDUSTRY/analysis_results/`

## 실행
- B 코드는 모든 파일이 한 폴더에 있다고 가정함. `preprocessing/b_customer/`의 결과 파일과 같은 폴더에서 실행

## 해석 주의
- 한국 수출량은 태웅 실제 운송량이 아니며, USD/kg는 제품 단가(운임 아님)
