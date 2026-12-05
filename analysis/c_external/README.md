# C 외부환경

> 코드는 담당자가 Pull Request로 추가할 예정 (아래는 추가할 파일과 구성 안내)

해상운임·통항 변화가 원인인가, 운임 예측은 쓸 만한가

## 분석 내용
- 운임 수준(저·중·고) × 방향(하락·횡보·상승) 9개 설명용 상태, 연속구간 62개, 전환 53회
- 같은 운임 상태에서의 주요 항로(수에즈·바브엘만데브·희망봉) 통항 비교
- 운임 예측 모델링 → `forecast/`

## 파일 구성
- `engine_build.py` : 실행 시작점. 입력 해시를 확인하고 `engine_analysis.analyze()` 호출
- `engine_analysis.py` : 2023~2025 개발기간 151회로 경계값을 정해 상태 라벨 부여, 연속구간·전환·상태별 프로필, 통항 지표, 민감도
- `forecast/` : 운임 예측 (아래 README)

- `engine_analysis.py`는 마지막에 `engine_figures.py`(그림·보고서)를 불러오는데, 이 파일은 패키지에 없어 끝까지 실행되지 않음 (CSV 결과는 그 전에 저장됨)

## 사용 데이터
| 코드 안 파일명 | 팀 공유 데이터 |
|---|---|
| `inputs/joined_features.csv` (입력) | `data/03_C_MARKET/freight/market_features_weekly.csv` |
| `market_states.csv` (출력) | `data/03_C_MARKET/regime/regime_labels.csv` |
| 구간·전환·프로필 (출력) | `data/03_C_MARKET/regime/runs.csv`, `transitions.csv`, `state_counts.csv`, `state_profiles.csv` |

## 해석 주의
- 9개 상태는 규칙으로 정의한 설명용 라벨이며 자연 군집·구조변화점이 아님
- 시장 운임지수는 태웅 계약운임이 아님
