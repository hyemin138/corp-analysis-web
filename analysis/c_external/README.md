# C 외부시장 분석

[대표 README](../../README.md)를 기준으로 `research.run c-preprocess → c-regime`를 실행합니다. 실제 계산은 `regime/engine.py`, 전처리는 `preprocessing/c_external`입니다. 없는 그림·보고서 모듈을 호출하지 않습니다.

완전입력 192개(개발151·이후설명41), 규칙9상태, 연속62구간, 유효53전환을 유지합니다. 출력은 `regime/analysis`입니다. 규칙 상태는 자연 군집·위험등급이 아니고 시장 운임은 태웅 계약운임이 아닙니다. 예측은 `forecast/`와 별도 Python 3.12 환경을 사용합니다.
