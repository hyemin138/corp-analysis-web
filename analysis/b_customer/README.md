# B 고객산업

주력 화주(석유화학) 수출 변화가 이익률과 연결되나

## 분석 내용
- 한국 PE·PP 수출 중량·단가·금액의 전년 동기 대비 변화와 종합물류 마진 비교
- 반례 확인 (2025Q3 수출중량 증가에도 마진 급락)
- 목적지 지역 구성과 국가 집중도(HHI)

## 파일 구성
- `analyze_b.py` : 분기 수출·마진 분석 (물량·단가 분해, 품목별 단가, 마진 대조)
- `analyze_b_region.py` : 지역·국가 집중도 분석

## 사용 데이터
### 입력 (코드가 읽는 위치 ← 팀 공유 데이터)
| 코드가 읽는 위치 (코드 폴더 기준) | 팀 공유 데이터 | 사용 코드 |
|---|---|---|
| `output/b_quarterly_trade_margin.csv` | `data/02_B_INDUSTRY/core/quarterly_trade_margin.csv` | `analyze_b.py` |
| `output/trade_hs_country_month.csv` | `data/02_B_INDUSTRY/core/trade_country_product_month.csv` | `analyze_b_region.py` |
| `country_region_map.csv` (`output/`가 아닌 코드와 같은 폴더) | `data/02_B_INDUSTRY/core/country_region_map.csv` | `analyze_b_region.py` |

- `preprocessing/b_customer/`를 새로 실행한 경우 위 파일이 같은 위치에 생성됨

### 결과 (`data/02_B_INDUSTRY/analysis_results/`와 같음)
| 코드 | 결과 |
|---|---|
| `analyze_b.py` | `output/b_analysis_summary.csv`, 그림 3개 `output/figures/b1~b3` |
| `analyze_b_region.py` | `output/b_region_summary.csv`, `output/b_region_focus_change.csv`, 그림 3개 `output/figures/b4~b6` |

- `analysis_results/product_region_quarter.csv`는 B 코드 결과가 아니라 팀 데이터를 정리할 때 따로 만든 품목×지역×분기 지원표 (DB·웹에서 사용)

## 실행
- 준비 : Python 3.12 이상, `pip install -r requirements.txt` (pandas·matplotlib·scipy, scipy는 스피어만 상관계수 계산에 필요)
- B 코드는 모든 파일이 한 폴더에 있다고 가정함. 위 표대로 입력 파일을 놓은 뒤 코드 폴더에서 실행

```powershell
python analyze_b.py
python analyze_b_region.py
```

- 직접 실행한 창에서는 끝난 뒤 "엔터를 누르면 종료합니다"에서 멈춤 (결과 확인용)

## 해석 주의
- 한국 수출량은 태웅 실제 운송량이 아니며, USD/kg는 제품 단가(운임 아님)
