# A·B·C 교차분석

> 코드는 담당자가 Pull Request로 추가할 예정 (아래는 추가할 파일과 구성 안내)

A 재무·B 수출·C 운임을 같은 기간 단위로 묶어 관계와 반례를 확인

## 분석 내용
- 운임 수준–종합물류 마진 상관 (Pearson r ≈ 0.041, p ≈ 0.885)
- 운임 변동성–마진 상관 (Spearman ρ ≈ −0.621, Holm p ≈ 0.121)
- B 반례 분기 확인, 비교기업 연도별 값
- 수에즈 경유 국가 수출의 기간 비교

## 파일 구성 (실행 순서)
1. `integrate_abc.py` : A·B·C 분기·연간 교차표 생성
2. `analyze_bc_cross.py` : B·C 월별 교차와 기간 비교
3. `validate_cross.py` : 결과 검증

## 사용 데이터
- 입력 : `data/06_SUPPORT_REFERENCE/exact_cross_inputs/` (교차분석 당시 입력 사본, 코드 안 파일명과 같음: `peer_panel.csv`, `b_quarterly_trade_margin.csv`, `trade_hs_country_month.csv`, `market_features_weekly.csv`, `regime_labels.csv`)
- 결과 : `data/05_ABC_BC_CROSS/`

## 보고서 반영 범위
- 분기 교차(`integrate_abc.py`, `validate_cross.py`) : 보고서 표 5-1(p.15)·부록 B(p.29), 브리핑보드 C·D 화면에 사용
- 월별 B·C 교차(`analyze_bc_cross.py`, 수에즈 경유국 수출 비중) : 탐색 분석으로 보고서·브리핑보드에는 미반영

## 해석 주의
- 15개 분기의 탐색적 관계로, 인과 근거로 쓰지 않음
