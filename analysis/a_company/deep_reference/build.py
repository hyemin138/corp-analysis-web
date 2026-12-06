"""심층 회계분석: 총이익 분해·사업표·직접 비교군·채권.

입력: data/a_deep_legacy/inputs / 출력: 분석 CSV.
주의: 별도 원본 연구 입력 폴더가 필요하다."""
from pathlib import Path
import csv, hashlib, json
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[3]/'data'/'a_deep_legacy'
def read(p):
    """지정한 입력 자료를 읽는다."""
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(name,rows):
    """분석 결과 CSV를 저장한다."""
    (ROOT/name).parent.mkdir(parents=True,exist_ok=True)
    keys=list(dict.fromkeys(k for r in rows for k in r))
    with (ROOT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,keys);w.writeheader();w.writerows(rows)
def num(x):
    """금액을 수치로 변환한다."""
    return int(x) if x else None
def main():
    """명령행 실행 절차를 처리한다."""
    panel=read(ROOT/'inputs/financial_panel.csv')
    target=[r for r in panel if r['company_id']=='taewoong']
    out=[]
    for r in target:
        a={k:r[k] for k in ['company','year','period','period_type','months','scope','revenue','cogs','gp','statement_source_id']}
        R,C,G=map(lambda k:int(r[k]),['revenue','cogs','gp'])
        assert R-C==G
        a.update(gpm=float(F(G,R)),cost_ratio=float(F(C,R)),unit='KRW',source_cell='financial_panel.csv: company_id,period; columns revenue,cogs,gp')
        prior=next((p for p in target if int(p['year'])==int(r['year'])-1 and p['period_type']==r['period_type']),None)
        if prior:
            P=int(prior['revenue']);H=int(prior['gp']);m0=F(H,P);m1=F(G,R);dr=R-P;dm=m1-m0
            seqR=dr*m0;seqM=R*dm;symR=dr*(m0+m1)/2;symM=dm*(P+R)/2
            assert seqR+seqM==G-H==symR+symM
            a.update(growth=float(F(dr,P)),delta_revenue=dr,delta_cogs=C-int(prior['cogs']),delta_gp=G-H,seq_revenue_effect=float(seqR),seq_margin_effect=float(seqM),sym_revenue_effect=float(symR),sym_margin_effect=float(symM),cross_term=float(dr*dm),sequential_residual=0,symmetric_residual=0)
        out.append(a)
    save('A_GROSS_PROFIT_DECOMPOSITION.csv',out)
    segments=read(ROOT/'inputs/finance_segments.csv')
    for r in segments:
        r.update(scope='공시 사업표; 연결 영업부문/모회사 별도와 구별',unit='KRW',precision='1000 KRW; derived subtraction retains source precision',gpm=float(F(int(r['gp_krw']),int(r['revenue_krw']))),limitation='연결조정 음수 비중 포함; 실제 사업 mix 인과 아님')
    save('A_SEGMENT_PROFITABILITY.csv',segments)
    peers=[]
    ids=['taewoong','hansol','intergis','kctc','hanjin','hanex','cj']
    available=sorted(set(r['company_id'] for r in panel))
    for r in panel:
        if r['period_type']!='FY' or r['company_id'] not in ids:continue
        a={k:r[k] for k in ['company_id','company','year','period','scope','statement_source_id','revenue','cogs','gp','op','cfo']}
        R=int(r['revenue']);a.update(cogs_ratio=int(r['cogs_expense'])/R,gpm=int(r['gp'])/R,sga_ratio=r['sga_operating_margin'] or r['sga_margin'],opm=int(r['op'])/R,cfo_margin=int(r['cfo'])/R,asset_turnover=r['asset_turnover_average'],dso_comparable=r['dso_comparable'],limitation=r['receivable_comparison_note'])
        peers.append(a)
    save('A_PEER_COST_MARGIN_COMPARISON.csv',peers)
    wc=read(ROOT/'inputs/finance_cash_ar_volume.csv')
    wc=[r for r in wc if r['unit']!='TEU']
    for r in wc:r.update(scope='consolidated',reuse='existing ROOTCAUSE result',period_type='FY' if r['period'].startswith('FY') else 'interim')
    save('A_BAD_DEBT_WORKING_CAPITAL.csv',wc)
    return
    save('A_B_C_EVIDENCE_REVIEW.csv',[dict(r,evidence_type='existing B observation; not customer linkage') for r in b])
    checks={'gross_identities':True,'rational_decomposition_residuals':0,'peer_ids_requested':ids,'available_ids':available,'status':'PENDING_INDEPENDENT_QA'}
    (ROOT/'logs/calculation_checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':
    main()
    from financial_extra import run
    run()

