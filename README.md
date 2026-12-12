# corp-analysis-web

태웅로직스 기업분석 리포트 및 웹서비스 (통계컨설팅 기말 프로젝트)

## 프로젝트 개요
- 분석 대상 : 태웅로직스 (국제물류 · 운송 설계 · 주선 · 통관)
- 핵심 문제 : 2025년 매출은 늘었는데 영업이익은 왜 크게 줄었는가
- 분석 결과를 경영진용 웹 브리핑보드로 제공

### 분석 관점 (A · B · C · D)
| 관점 | 질문 | 폴더 |
|---|---|---|
| A 회사 | 영업이익 감소는 어디서 생겼나 (재무 진단, 경쟁사 비교, 매출채권) | `analysis/a_company/` |
| B 고객산업 | 주력 화주(석유화학) 수출 변화가 이익률과 연결되나 | `analysis/b_customer/` |
| C 외부환경 | 해상운임·통항 변화가 원인인가, 운임 예측은 쓸 만한가 | `analysis/c_external/` |
| D 경영전략 | A·B·C 근거로 무엇을 할 것인가 (전략·KPI·기대효과) | `analysis/d_strategy/` |
| A·B·C 교차 | 운임·수출·마진을 같은 기간으로 묶어 관계와 반례 확인 | `analysis/abc_cross/` |

## 링크
- 배포 주소 : (배포 후 작성)
- 보고서 (Notion) : (링크 작성)
- 발표자료 : (링크 작성)

## 기술 스택
- 분석·전처리 : Python
- 시안 : HTML
- 웹 : React
- DB·인증 : Supabase
- 배포 : Vercel

## 폴더 구성
```
corp-analysis-web/
├── preprocessing/              # 원자료 → 분석용 데이터 정제
│   ├── a_company/              # A: DART 공시 재무·사업 원문 수집 정리
│   ├── b_customer/             # B: 관세청 PE·PP 수출 수집·정제, 종합물류 분기 마진 복원
│   └── c_external/             # C: 운임·통항 원자료 정제
├── analysis/                   # 분석·검정·모델링
│   ├── a_company/              # A: 재무지표, 영업이익 감소 분해, 경쟁사 비교
│   │   └── deep_reference/     # A: 심층 회계 분석 (총이익 분해, 사업부문, 현금흐름 검증)
│   ├── b_customer/             # B: 수출 물량·단가와 마진 비교, 목적지·국가 집중도
│   ├── c_external/             # C: 운임·통항 분석
│   │   ├── regime/             # C: 운임 9개 상태·구간·전환, 항로별 통항 비교
│   │   ├── forecast/           # C: 운임 예측 11개 모델 비교 (경보용)
│   │   └── runner/             # C: 단계별 실행·입력 검증·재현 대조·단위 테스트
│   ├── abc_cross/              # A·B·C 분기 교차분석 (운임–마진 상관, 반례)
│   └── d_strategy/             # D: 4대 전략·KPI·기대효과 가정 (코드 없음)
├── prototype/                  # 브리핑보드 HTML 시안 (관점별 + 통합본, 배포 안 함)
├── web/                        # 실제 웹 브리핑보드 (React, Vercel 배포, 성능 보고서 `PERFORMANCE_REPORT.md`)
├── db/                         # Supabase 테이블·RLS 보안 설정
└── data/                       # 저장소에 없음, 팀 공유 데이터를 풀어 두는 곳 (「데이터 준비」)
```
- 각 폴더의 실행 순서·입출력 파일은 폴더 안 README 참고

## 데이터 흐름
원자료 → `preprocessing/` (정제) → `analysis/` (분석·모델링) → Supabase 적재 → `web/` 브리핑보드
- 보고서·발표·웹의 수치는 모두 분석 결과 한 곳(Supabase)에서 가져옴 (수치 불일치 방지)
- `prototype/`의 HTML 시안은 `web/` 화면 구성의 기준

## 데이터 준비
- 데이터는 저장소에 올리지 않음 (공공 데이터 재배포 권한 미확인, 팀 내부 연구용)
- 팀 공유 ZIP(`TAEWOONG_TEAM_DATA_FINAL.zip`)의 내용을 저장소 루트의 `data/`에 풀면 코드 README의 경로와 맞음 (`data/`는 `.gitignore`에 등록)
- 먼저 읽을 문서 : `data/00_START_HERE/README.md` (데이터 사전·카탈로그)
- 데이터 검증 : `cd data && python -B 06_SUPPORT_REFERENCE/code/verify_team_data.py`
- CSV는 문자열로 읽기 : `pd.read_csv(path, dtype=str, keep_default_na=False, encoding='utf-8-sig')` (국가코드 `NA` = 나미비아, 결측 아님)
- C 외부환경 재현은 팀 ZIP 외에 별도 원 입력 스냅숏(`_local/work/`)과 C 실행기(`analysis/c_external/runner/`)를 사용함 → `analysis/c_external/README.md` 참고

## 팀원 및 역할
| 이름 | 분석 (주 담당) | 브리핑보드 시안(HTML) | 웹·DB |
|---|---|---|---|
| 정혜민 (팀장) | B 고객산업 | B 화면 | |
| 김승범 | A 회사 | A 화면, A·B·C·D 통합 | |
| 박수용 | C 외부환경 | C 화면 | |
| 이예진 | A 회사 | | 웹 구현(React), DB(Supabase) |

- 관점별로 주 담당을 나눴지만, 분석 방향과 결과는 팀 회의에서 함께 검토하고 정함
- 데이터 수집과 D 경영전략(결론)은 팀 전체가 함께 진행

## 협업 규칙
### 커밋 메시지
`분류: 한 일` 형식으로 작성
- `기능:` 새 기능 추가
- `수정:` 버그 수정
- `데이터:` 전처리 코드·데이터 추가·변경
- `분석:` 통계 분석 추가·변경
- `문서:` README 등 문서
- `설정:` .gitignore, 패키지, 배포 설정

### 작업 방식
- `main`은 항상 동작하는 상태로 유지
- 팀원은 각자 브랜치에서 작업 후 Pull Request로 병합 (`main` 직접 푸시 불가)
- 팀장은 `main`에 직접 병합 가능
- `.env`(Supabase 키 등)는 절대 커밋하지 않음

## 파일 추가 방법

### 어디에 넣나
| 파일 종류 | 위치 | 예 |
|---|---|---|
| 원자료 수집·정제 코드 | `preprocessing/<관점>/` | `preprocessing/c_external/build_market_features.py` |
| 분석·검정·모델링 코드 | `analysis/<관점>/` | `analysis/c_external/forecast/forecast_models.py` |
| HTML 시안 | `prototype/` | `prototype/c_external.html` |
| React 웹 | `web/` | |
| 테이블 SQL·RLS | `db/` | |
| 데이터(CSV·PDF·엑셀) | 올리지 않음 | 팀 공유 ZIP으로 전달 |

- 관점 폴더 이름 : `a_company`, `b_customer`, `c_external`, `abc_cross`, `d_strategy`
- 서로 불러 쓰는(`import`) 코드는 같은 폴더에 둠
- 새 파일을 넣으면 그 폴더 README의 파일 구성(실행 순서)에 한 줄 추가

### 순서 (팀원)
1. GitHub 저장소에서 `main` 기준으로 브랜치 만들기 (예: `c-external-features`)
2. 그 브랜치에서 위 표의 위치에 파일 추가 (Add file → Upload files)
3. 커밋 메시지 `분류: 한 일` 형식 (예: `데이터: C 주간 특징표 생성 코드 추가`)
4. Pull Request 만들기 → 팀장이 확인 후 병합

### 코드 주석 규칙
- 파일 맨 위 : 무엇을 하는지 한 줄, 입력·출력 파일, 주의할 점
- 함수마다 : 무엇을 하는지 한 줄 (필요하면 두 줄)
- 긴 함수 안 : 단계 구분 주석 (`# 1. ...`, `# 2. ...`)
- 짧고 핵심만, 이모지 쓰지 않음

```python
"""C 운임 예측용 특징·정답 생성 (모델 학습 없음)

입력: inputs/routes.csv
출력: inputs/forecast_features.csv
주의: forecast_models.py가 이 파일을 불러 쓰므로 같은 폴더에 둠
"""

def build(delay=1):
    """예측 시점별 특징과 28일 뒤 정답을 만든다."""
    # 1. 노선 운임으로 EUMED 계산
    ...
```
