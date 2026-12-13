"""사업표 구성효과와 9개월 현금흐름의 세부 항목을 계산한다.

입력: build.py 결과 및 보관 공시 / 출력: 분석 CSV와 logs.
주의: 보관 HTML 필요."""
from build import ROOT,read,save
from fractions import Fraction as F
from statistics import median
from lxml import html
import re


def n(x):
    """공시 금액의 부호와 쉼표를 처리한다."""
    return int(x.replace(',','').replace('(','-').replace(')','')) if x!='-' else 0


def tables(file):
 """공시 HTML에서 표를 추출한다."""
 d=(ROOT/'sources'/file).read_bytes();enc='euc-kr' if re.search(br'charset\s*=\s*["\x27]?(?:euc-kr|ks_c_5601|cp949)',d[:3000],re.I) else 'utf-8'
 return [[[' '.join(' '.join(c.itertext()).split()) for c in r.xpath('./td|./th')] for r in t.xpath('./tr|./thead/tr|./tbody/tr|./tfoot/tr')] for t in html.fromstring(d.decode(enc)).xpath('//table')]


def run():
 """사업표 구성효과와 현금흐름 세부 분석을 생성한다."""
 p=read(ROOT/'inputs/financial_panel.csv');peers=read(ROOT/'A_PEER_COST_MARGIN_COMPARISON.csv');assert len(peers)==42
 for r in peers:
  s=next(a for a in p if a['company_id']==r['company_id'] and a['period']==r['period']);R=int(s['revenue']);r.update(sga_face_ratio=int(s['sga_face'])/R,sga_operating_ratio=s['sga_operating_margin'],bad_debt_location=s['bad_debt_location'],outside_sga_bad_debt=s['outside_sga_bad_debt'],cost_sign_policy=s['cost_sign_policy'],revenue_growth=s['revenue_growth'])
 save('A_PEER_COST_MARGIN_COMPARISON.csv',peers)
 changes=[]
 for i in sorted(set(r['company_id'] for r in peers)):
  a=next(r for r in peers if r['company_id']==i and r['year']=='2024');b=next(r for r in peers if r['company_id']==i and r['year']=='2025')
  changes.append(dict(company_id=i,delta_gp=int(b['gp'])-int(a['gp']),delta_opm_pp=100*(float(b['opm'])-float(a['opm'])),delta_cogs_ratio_pp=100*(float(b['cogs_ratio'])-float(a['cogs_ratio'])),counterexample=float(b['opm'])>float(a['opm']) or float(b['gpm'])>float(a['gpm'])))
 save('logs/financial_peer_changes.csv',changes);save('logs/financial_peer_medians.csv',[dict(metric=k,n=6,median=median(r[k] for r in changes if r['company_id']!='taewoong')) for k in ['delta_gp','delta_opm_pp','delta_cogs_ratio_pp']])
 gross=read(ROOT/'A_GROSS_PROFIT_DECOMPOSITION.csv')
 for r in gross:
  a=next((x for x in gross if int(x['year'])==int(r['year'])-1 and x['period_type']==r['period_type']),None)
  if a:r.update(cogs_growth=float(F(int(r['cogs'])-int(a['cogs']),int(a['cogs']))),gp_growth=float(F(int(r['gp'])-int(a['gp']),int(a['gp']))))
 save('A_GROSS_PROFIT_DECOMPOSITION.csv',gross)
 seg=read(ROOT/'A_SEGMENT_PROFITABILITY.csv');mix=[];sums=[]
 for period in sorted(set(r['period'] for r in seg)):
  components=[r for r in seg if r['period']==period and r['segment'] in ['종합물류','종속법인','연결조정']]
  total=next((r for r in seg if r['period']==period and r['segment']=='사업표 합계'),None)
  if not total:continue
  for key in ['revenue_krw','cogs_krw','gp_krw']:
   residual=int(total[key])-sum(int(r[key]) for r in components)
   sums.append(dict(period=period,metric=key,component_sum=sum(int(r[key]) for r in components),disclosed_total=total[key],residual_krw=residual,precision='1000 KRW; preserve rounding'))
 save('logs/financial_segment_sums.csv',sums)
 for a,b in [('FY24','FY25'),('25M9','26M9'),('25Q3','26Q3')]:
  actual=['종합물류','종속법인','연결조정']
  aa={r['segment']:r for r in seg if r['period']==a and r['segment'] in actual};bb={r['segment']:r for r in seg if r['period']==b and r['segment'] in actual}
  if not aa or aa.keys()!=bb.keys():continue
  R0=sum(int(r['revenue_krw']) for r in aa.values());R1=sum(int(r['revenue_krw']) for r in bb.values());total=F(0)
  for s in aa:
   x,y=aa[s],bb[s];w0=F(int(x['revenue_krw']),R0);w1=F(int(y['revenue_krw']),R1);m0=F(int(x['gp_krw']),int(x['revenue_krw']));m1=F(int(y['gp_krw']),int(y['revenue_krw']));u=(w1-w0)*(m0+m1)/2;v=(m1-m0)*(w0+w1)/2;total+=u+v
   mix.append(dict(prior=a,current=b,segment=s,mix_pp=float(u*100),within_pp=float(v*100),limitation='negative consolidation weight; descriptive only'))
  assert total==sum(F(int(r['gp_krw']),R1) for r in bb.values())-sum(F(int(r['gp_krw']),R0) for r in aa.values())
 save('logs/financial_segment_mix.csv',mix)
 rows=[]
 for file in ['finance_taewoong_q3_notes.html','finance_taewoong_25q3_notes.html','finance_taewoong_q3_cfs.html']:
  for ti,t in enumerate(tables(file)):
   note=any('영업활동관련자산' in ''.join(r).replace(' ','') for r in t) and any('조정항목' in ''.join(r) for r in t)
   face=any(r and r[0]=='영업활동현금흐름' for r in t)
   if not(note or face):continue
   for ri,r in enumerate(t):
    if len(r)!=3:continue
    try:v=[n(x)*(1000 if note else 1) for x in r[1:]]
    except ValueError:continue
    rows.append(dict(file=file,table=ti,row=ri,account=r[0],current_krw=v[0],prior_krw=v[1],delta_krw=v[0]-v[1],precision='1000 KRW' if note else '1 KRW',additivity='subtotals overlap; do not sum all rows'))
 save('logs/financial_cfo_source_rows.csv',rows)
 wc=read(ROOT/'A_BAD_DEBT_WORKING_CAPITAL.csv')
 for r in rows:
  if '25q3' in r['file']:continue
  for p,k in [('26M9','current_krw'),('25M9','prior_krw')]:wc.append(dict(period=p,metric=r['account'],value=r[k],unit='KRW',source=f"{r['file']}#table={r['table']};row={r['row']};{k}",scope='consolidated 9M',precision=r['precision']))
 save('A_BAD_DEBT_WORKING_CAPITAL.csv',wc)
