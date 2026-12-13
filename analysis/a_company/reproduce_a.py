"""팀 공유 CSV로 A 재무진단의 핵심 수치를 재계산한다.

입력: data/01_A_COMPANY/core 및 analysis_results/deep
출력: data/a_reproduction/ (원본 CSV는 수정하지 않음)
주의: 저장된 공시 추출값을 재계산하며 원공시 대사 자체는 수행하지 않는다.
"""
import argparse
from pathlib import Path
from fractions import Fraction
from statistics import median
import math
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
EOK = 100_000_000


def one(frame, **conditions):
    """키가 정확히 한 행을 가리키는지 확인한다."""
    for key, value in conditions.items():
        frame = frame[frame[key] == value]
    if len(frame) != 1:
        raise ValueError(f'행 선택 실패: {conditions}, {len(frame)}개')
    return frame.iloc[0]


def ratio(num, den):
    """분모가 양수일 때만 비율을 계산한다."""
    return num / den if pd.notna(den) and den > 0 else float('nan')


def profit(old, new):
    """영업이익 변화를 총이익·대손·기타 판관비·기타영업항목으로 분해한다."""
    delta = lambda key: int(new[key]) - int(old[key])
    gp = delta('gp')
    debt = -delta('bad_debt')
    other = -(delta('sga_expense') - delta('bad_debt'))
    residual = delta('op') - gp - debt - other
    return gp, debt, other, residual


def symmetric(old, new):
    """평균 매출·평균 마진을 이용해 총이익 변화의 대칭분해를 계산한다."""
    r0, r1 = int(old.revenue), int(new.revenue)
    g0, g1 = int(old.gp), int(new.gp)
    m0, m1 = Fraction(g0, r0), Fraction(g1, r1)
    scale = (r1-r0)*(m0+m1)/2
    margin = (m1-m0)*(r0+r1)/2
    assert scale + margin == g1-g0
    return float(scale), float(margin)


def main(data, output):
    """재무 패널과 보관 주석 추출표에서 지표를 계산하고 보고서 표시값과 대조한다."""
    base = data / '01_A_COMPANY'
    panel = pd.read_csv(base/'core/financial_panel.csv')
    groups = pd.read_csv(base/'core/company_groups.csv', dtype={'stock_code': str})
    deep = base/'analysis_results/deep'
    segments = pd.read_csv(deep/'A_SEGMENT_PROFITABILITY.csv')
    credit = pd.read_csv(deep/'A_BAD_DEBT_WORKING_CAPITAL.csv')
    original_bridge = pd.read_csv(base/'analysis_results/accounting_bridge.csv')
    output.mkdir(parents=True, exist_ok=True)
    checks = []

    def check(label, actual, expected, tolerance, unit, source):
        """공시 추출값의 재계산 결과를 허용 반올림 범위와 비교한다."""
        ok = math.isclose(actual, expected, rel_tol=0, abs_tol=tolerance)
        checks.append(dict(metric=label, calculated=actual, reference=expected,
                           tolerance=tolerance, unit=unit, result='PASS' if ok else 'FAIL', source=source))

    # 1. 같은 회계 범위와 기간의 태웅 연결 손익
    old = one(panel, company_id='taewoong', period='FY2024')
    new = one(panel, company_id='taewoong', period='FY2025')
    src = 'financial_panel.csv: FY2024/FY2025; 보고서 v3 p.8~9'
    for row in (old, new):
        assert int(row.revenue)-int(row.cogs_expense)==int(row.gp)
    check('매출 증가율', (new.revenue/old.revenue-1)*100, 7.04, .0051, '%', src)
    check('매출원가 증가율', (new.cogs_expense/old.cogs_expense-1)*100, 9.41, .0051, '%', src)
    for row, exp in [(old, 3.91), (new, .20)]:
        check(f'{row.period} 영업이익률', row.op/row.revenue*100, exp, .0051, '%', src)
    gp, debt, other, residual = profit(old, new)
    bridge = one(original_bridge, company_id='taewoong', to_period='FY2025')
    for label, actual, expected in [('총이익 감소',gp,-139.60),('대손 증가의 이익 효과',debt,-114.92),('기타 판관비 효과',other,-131.20),('영업이익 감소',int(new.op)-int(old.op),-385.73)]:
        check(label, actual/EOK, expected, .0051, '억원', src)
    check('영업이익 분해 잔차', residual, 0, 0, '원', src)
    check('기존 bridge 원단위 대조', gp, bridge.gp_effect, .01, '원', 'accounting_bridge.csv')
    scale, margin = symmetric(old, new)
    check('매출 규모 효과', scale/EOK, 73.49, .0051, '억원', src)
    check('총이익률 효과', margin/EOK, -213.09, .0051, '억원', src)
    check('대손 제외 이익률 변화', ((new.op+new.bad_debt)/new.revenue-(old.op+old.bad_debt)/old.revenue)*100, -2.69, .0051, '%p', src)

    # 2. 동결된 직접 비교기업 분류 사용 (태웅은 중앙값에서 제외)
    ids = groups.loc[groups.business_class.eq('direct'), 'company_id'].tolist()
    assert len(ids)==6 and 'taewoong' not in ids
    comparison = []
    for cid in ['taewoong', *ids]:
        a = one(panel, company_id=cid, period='FY2024')
        b = one(panel, company_id=cid, period='FY2025')
        comparison.append(dict(company_id=cid, company=b.company,
                               opm_2024=a.op/a.revenue*100, opm_2025=b.op/b.revenue*100,
                               opm_change_pp=(b.op/b.revenue-a.op/a.revenue)*100,
                               gpm_2025=b.gp/b.revenue*100,
                               cost_after_gp_2025=(b.gp-b.op)/b.revenue*100,
                               cogs_ratio_change_pp=(b.cogs_expense/b.revenue-a.cogs_expense/a.revenue)*100))
    peers = pd.DataFrame(comparison).sort_values('opm_change_pp')
    peer_median = median(peers.loc[peers.company_id.ne('taewoong'),'opm_change_pp'])
    check('직접 6개사 중앙값', peer_median, -.364805, .000001, '%p', 'financial_panel.csv, company_groups.csv; v3 p.29 V1')
    check('태웅 영업이익률 변화', comparison[0]['opm_change_pp'], -3.709461, .000001, '%p', 'v3 p.29 V1')
    check('태웅 하락폭/비교군 중앙값', abs(comparison[0]['opm_change_pp']/peer_median), 10.2, .05, '배', 'v3 p.10')
    check('태웅 하락폭 순위(하락순)', float(peers.iloc[0].company_id=='taewoong'), 1, 0, '여부', 'v3 p.10')
    peers.to_csv(output/'peer_comparison.csv', index=False, encoding='utf-8-sig')

    # 3. 사업표의 매출과 원가 (연결조정 포함; 영업부문 공시와 구분)
    for period, expected in [('FY24',10.24),('FY25',8.11),('25Q3',5.37),('26Q3',10.31)]:
        row = one(segments, period=period, segment='종합물류')
        assert int(row.revenue_krw)-int(row.cogs_krw)==int(row.gp_krw)
        check(f'{period} 종합물류 GPM', row.gp_krw/row.revenue_krw*100, expected, .0051, '%', 'A_SEGMENT_PROFITABILITY.csv; v3 p.9, B 대시보드')
    s0=one(segments, period='FY24',segment='종합물류'); s1=one(segments,period='FY25',segment='종합물류')
    check('종합물류 총이익 변화',(s1.gp_krw-s0.gp_krw)/EOK,-135.01,.0051,'억원','A_SEGMENT_PROFITABILITY.csv; v3 p.9')

    # 4. 채권 경과기간과 총채권 기준 회수일수 근사
    credit_rows=[]
    for period, row, expected_days, expected_age in [('FY24',old,49.96,1.70),('FY25',new,47.92,13.32)]:
        values={key:int(one(credit,period=period,metric=key).value) for key in ['매출채권 총액','매출채권 대손충당금','매출채권 순액','1년 초과']}
        gross, allowance, net, aged=values.values()
        assert gross-allowance==net
        gross_days=gross/row.revenue*365; net_days=net/row.revenue*365
        age_pct=aged/gross*100
        check(f'{period} 총채권 회수일수',gross_days,expected_days,.0051,'일','A_BAD_DEBT_WORKING_CAPITAL.csv; v3 p.8, 12')
        check(f'{period} 1년 초과 채권 비중',age_pct,expected_age,.0051,'%','A_BAD_DEBT_WORKING_CAPITAL.csv; v3 p.21')
        credit_rows.append(dict(period=period,gross_krw=gross,allowance_krw=allowance,net_krw=net,aged_krw=aged,allowance_pct=allowance/gross*100,gross_days=gross_days,net_days=net_days,aged_pct=age_pct))
    pd.DataFrame(credit_rows).to_csv(output/'receivables.csv',index=False,encoding='utf-8-sig')
    # 5. 동일 9개월 누적 현금흐름 비교
    a=one(panel,company_id='taewoong',period='2025M9'); b=one(panel,company_id='taewoong',period='2026M9')
    check('2026년 9개월 영업이익',b.op/EOK,222.46,.0051,'억원','financial_panel.csv; v3 p.12')
    check('2026년 9개월 CFO',b.cfo/EOK,-161.68,.0051,'억원','financial_panel.csv; v3 p.12')
    check('9개월 CFO 변화',(b.cfo-a.cfo)/EOK,-240.71,.0051,'억원','financial_panel.csv; v3 p.12')
    # 보고서의 9개월 CFO 구성은 보관 주석 행을 이용해 차이를 구한다.

    def cash_delta(metric):
        """동일 9개월 누적 현금흐름 주석의 전년 대비 변화를 구한다."""
        return (int(one(credit,period='26M9',metric=metric).value)-int(one(credit,period='25M9',metric=metric).value))/EOK
    for metric,expected in [('당기순이익(손실)',101.22),('조정항목:',102.82),('영업활동관련자산ㆍ부채의변동 :',-464.12),('매출채권의감소(증가)',-525.67)]:
        check('CFO '+metric,cash_delta(metric),expected,.0051,'억원','A_BAD_DEBT_WORKING_CAPITAL.csv; v3 p.12 표 3-6')
    result=pd.DataFrame(checks)
    result.to_csv(output/'verification.csv',index=False,encoding='utf-8-sig')
    print(result[['metric','calculated','reference','result']].to_string(index=False))
    print(f"PASS {result.result.eq('PASS').sum()}/{len(result)}")
    if not result.result.eq('PASS').all():
        raise SystemExit(1)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data',type=Path,default=ROOT/'data')
    parser.add_argument('--output',type=Path,default=None)
    args=parser.parse_args()
    main(args.data,args.output or args.data/'a_reproduction')
