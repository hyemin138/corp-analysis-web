"""Reviewed metadata-only amendment; no financial cell is changed.

Source: TAEWOONG_RESEARCH_FINALIZATION_V2/review_20261124/code/apply_qa.py,
the 42-row peer limitation amendment (not its other research sections).
"""
from research.a_company.analysis.decompose import ROOT, read, save


def run():
    rows = read(ROOT/'A_PEER_COST_MARGIN_COMPARISON.csv')
    for x in rows:
        note = ' 사업구조(해운/3PL/택배/포워딩·자산보유·외주)가 달라 동일계약 비교가 아니다. sga_face_ratio는 원부호로 CJ·한진 일부행이 음수이며 양의비용 비교에는 sga_ratio를 보되 영업대손 위치 미확인 행의 동일정의 비교는 제한된다.'
        if x.get('bad_debt_location') == 'NA_unverified':
            note += ' 영업대손위치 NA_unverified: 태웅과SGA율을동일정의로단정금지.'
        if x['company_id'] == 'intergis' and x['year'] == '2020':
            note += ' 원문은주주총회첨부 비교열(확정판본사용 공동검토 필요).'
        if x['company_id'] == 'hanex' and x['year'] == '2022':
            note += ' 2023년7월접수 소스의정정/지연제출 성격미확정.'
        x['limitation'] += note
    save('A_PEER_COST_MARGIN_COMPARISON.csv', rows)
