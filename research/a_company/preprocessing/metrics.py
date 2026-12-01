from pathlib import Path
import csv,json,hashlib,re
from functools import lru_cache
from fractions import Fraction as F
from research.runtime import area_root
ROOT=area_root("a_company")
import numpy as np
import pandas as pd
import math
INPUT=ROOT/"metric_inputs"
RAW=['revenue','cogs','gp','sga_face','op','net_income','assets','liabilities','equity','current_assets','current_liabilities','cfo','ar_statement','ppe','cash','bad_debt']


METRICS={
 'revenue_growth':('매출성장률','fraction','(R_t/R_t-1)-1; prior revenue>0'),
 'op_growth':('OP성장률','fraction','(OP_t/OP_t-1)-1; prior OP>0 only'),
 'gp_margin':('총이익률','fraction','GP/revenue'), 'op_margin':('영업이익률','fraction','OP/revenue'),
 'net_margin':('순이익률','fraction','NI/revenue; consolidated total NI'),
 'sga_margin':('본표판관비율','fraction','positive-expense SGA_face/revenue; excludes outside-SGA operating debt expense'),
 'sga_gp_burden':('SGA/GP','fraction','positive-expense SGA_face/GP; GP>0'),
 'sga_operating_margin':('대손위치통일SGA율','fraction','SGA_face + known outside-SGA operating bad debt, divided by revenue; unknown outside classification NA'),
 'roa_average':('평균자산ROA','fraction','NI/((assets_t+assets_t-1)/2); FY only'),
 'roe_average':('평균자본ROE','fraction','NI/((equity_t+equity_t-1)/2); both end equity and average>0; FY only'),
 'roa_closing':('기말자산ROA','fraction','NI/assets_t; FY only; alternative denominator'),
 'roe_closing':('기말자본ROE','fraction','NI/equity_t; equity_t>0; FY only'),
 'current_ratio':('유동비율','ratio','current_assets/current_liabilities; denominator>0'),
 'liabilities_assets':('부채/자산','fraction','liabilities/assets; denominator>0'),
 'liabilities_equity':('부채/자본','ratio','liabilities/equity; equity>0'),
 'cfo_margin':('CFO/매출','fraction','CFO/revenue'), 'cfo_minus_op':('CFO-OP','KRW','CFO-OP; not cash-conversion causal attribution'),
 'asset_turnover_average':('평균자산회전율','times','revenue/((assets_t+assets_t-1)/2); FY only'),
 'asset_turnover_closing':('기말자산회전율','times','revenue/assets_t; FY only; alternative denominator'),
 'ppe_assets':('유형자산/자산','fraction','PPE/assets; ROU classification differs'),
 'bad_debt_margin':('영업대손/매출','fraction','known operating bad-debt expense/revenue; NA is not zero'),
 'ar_revenue_closing':('기말채권/매출','ratio','ar_statement/revenue; mixed definitions, within-company only; NO cross-firm ranking')}


def read(name):return pd.read_csv(INPUT/name,keep_default_na=True)


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def json_safe(x):
 if isinstance(x,dict):return {str(k):json_safe(v) for k,v in x.items()}
 if isinstance(x,(list,tuple)):return [json_safe(v) for v in x]
 if isinstance(x,(np.integer,)):return int(x)
 if isinstance(x,(np.floating,float)):return None if not math.isfinite(x) else float(x)
 if pd.isna(x):return None
 return x


def js(path,obj):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(json_safe(obj),ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')


def save(path,frame):
 path.parent.mkdir(parents=True,exist_ok=True)
 frame.to_csv(path,index=False,encoding='utf-8-sig',lineterminator='\n',float_format='%.15g',na_rep='')


def div(a,b):return a/b if pd.notna(a) and pd.notna(b) and b>0 else np.nan


def freeze():return json.loads((INPUT/'business_classification.json').read_text(encoding='utf-8'))


def peer_table():
 sel=read('selection.csv');cl=freeze()['classes'];sel['business_class']=sel.company_id.map(cl).fillna('excluded')
 sel['stock_code']=sel.stock_code.map(lambda v:str(int(v)).zfill(6) if pd.notna(v) else '')
 sel.loc[sel.role=='auxiliary','business_class']='auxiliary_industry'
 sel['analysis_included']=(sel.fit_eligible==True)&sel.role.isin(['primary','auxiliary'])
 sel['classification_uncertain']=sel.company_id.isin(freeze()['boundary_uncertain'])
 sel['same_tender_customer_proven']=False;sel['market_share_proven']=False
 sel['class_basis']='official_business_overlap; see evidence_register business rows; not financial distance'
 return sel


def build_metrics():
 p=read('financial_panel.csv');g=peer_table();eligible=set(g[g.analysis_included].company_id)
 p=p[p.company_id.isin(eligible)&(p.scope=='consolidated')].copy();p['period_type']='FY';p['months']=12
 p['filed']=p['filed'].fillna(p['statement_filed']);p['edition']=p['edition'].fillna(p['statement_edition'])
 m=read('legacy_peer_panel.csv');m=m[m.period_type=='M9'].copy()
 for c in RAW:
  if c not in m:m[c]=np.nan
 m['role']='primary';m['filed']=m.statement_filed;m['edition']=m.statement_edition
 p=pd.concat([p,m],ignore_index=True).sort_values(['company_id','period_type','year']).reset_index(drop=True)
 p['business_class']=p.company_id.map(freeze()['classes']).fillna('auxiliary_industry')
 rows=[]
 for r in p.to_dict('records'):
  c=r['company_id'];y=int(r['year']);fy=r['period_type']=='FY'
  prev=p[(p.company_id==c)&(p.period_type==r['period_type'])&(p.year==y-1)]
  old=prev.iloc[0].to_dict() if len(prev)==1 else {}
  # Signed statements explicitly disclose negative cost/SGA in 9 FY rows.
  signed='signed expense' in str(r.get('cogs_sign_convention',''))
  r['cogs_expense']=-r['cogs'] if signed else r['cogs']
  r['sga_expense']=-r['sga_face'] if signed else r['sga_face']
  r['cost_sign_policy']='negative_as_expense' if signed else 'positive_as_expense'
  r['other_operating_items']=r['op']-r['gp']+r['sga_expense']
  known=c in ['taewoong','hansol','intergis','kctc'] and pd.notna(r['bad_debt'])
  r['bad_debt_location']='outside_face_SGA' if c=='intergis' and known else 'included_in_face_SGA' if known else 'NA_unverified'
  outside=r['bad_debt'] if c=='intergis' and known else 0 if known else np.nan
  r['outside_sga_bad_debt']=outside
  r['sga_operating']=r['sga_expense']+outside if known else np.nan
  r['other_sga']=r['sga_expense'] if c=='intergis' and known else r['sga_expense']-r['bad_debt'] if known else np.nan
  r['other_operating_ex_bad_debt']=r['other_operating_items']+outside if known else np.nan
  r['prior_revenue']=old.get('revenue',np.nan);r['prior_op']=old.get('op',np.nan)
  r['prior_assets']=old.get('assets',np.nan) if fy else np.nan;r['prior_equity']=old.get('equity',np.nan) if fy else np.nan
  r['average_assets']=(r['assets']+r['prior_assets'])/2 if fy else np.nan
  r['average_equity']=(r['equity']+r['prior_equity'])/2 if fy else np.nan
  r['revenue_growth']=div(r['revenue'],r['prior_revenue'])-1
  r['op_growth']=div(r['op'],r['prior_op'])-1
  r['op_growth_status']='prior_missing' if pd.isna(r['prior_op']) else 'prior_nonpositive_growth_NA' if r['prior_op']<=0 else 'positive_prior'
  r['revenue_change']=r['revenue']-r['prior_revenue'];r['op_change']=r['op']-r['prior_op']
  for out,num in [('gp_margin','gp'),('op_margin','op'),('net_margin','net_income'),('cfo_margin','cfo'),('bad_debt_margin','bad_debt')]:r[out]=div(r[num],r['revenue'])
  r['sga_margin']=div(r['sga_expense'],r['revenue']);r['sga_gp_burden']=div(r['sga_expense'],r['gp']);r['sga_operating_margin']=div(r['sga_operating'],r['revenue'])
  for out,num,den in [('current_ratio','current_assets','current_liabilities'),('liabilities_assets','liabilities','assets'),('liabilities_equity','liabilities','equity'),('ppe_assets','ppe','assets'),('ar_revenue_closing','ar_statement','revenue')]:r[out]=div(r[num],r[den])
  r['cfo_minus_op']=r['cfo']-r['op'];r['interest_expense']=np.nan;r['interest_coverage']=np.nan;r['dso_comparable']=False
  for out,num,den in [('roa_average','net_income','average_assets'),('roe_average','net_income','average_equity'),('asset_turnover_average','revenue','average_assets'),('roa_closing','net_income','assets'),('roe_closing','net_income','equity'),('asset_turnover_closing','revenue','assets')]:
   r[out]=div(r[num],r[den]) if fy else np.nan
  if r['equity']<=0 or r['prior_equity']<=0:r['roe_average']=np.nan
  r['receivable_comparison_note']='Mixed statement labels/contract assets; no cross-firm DSO rank'
  rows.append(r)
 keep=['company_id','company','year','period','period_type','months','scope','role','business_class','currency','statement_source_id','filed','edition']+RAW+['cogs_expense','sga_expense','cost_sign_policy','other_operating_items','bad_debt_location','outside_sga_bad_debt','sga_operating','other_sga','other_operating_ex_bad_debt','prior_revenue','prior_op','prior_assets','prior_equity','average_assets','average_equity','revenue_change','op_change','op_growth_status']+list(METRICS)+['interest_expense','interest_coverage','dso_comparable','receivable_comparison_note']
 return pd.DataFrame(rows)[keep]


def bridges(m):
 rows=[]
 for period_type in ['FY','M9']:
  d=m[m.period_type==period_type]
  for c in sorted(d.company_id.unique()):
   z=d[d.company_id==c].sort_values('year')
   for i in range(1,len(z)):
    a,b=z.iloc[i-1],z.iloc[i]
    if b.year!=a.year+1:continue
    delta=lambda col:b[col]-a[col]
    gp=delta('gp');sg=-delta('sga_expense');other=delta('other_operating_items');op=delta('op')
    bd=-delta('bad_debt');os=-delta('other_sga');ot=delta('other_operating_ex_bad_debt')
    rows.append(dict(company_id=c,company=b.company,role=b.role,period_type=period_type,from_period=a.period,to_period=b.period,year=int(b.year),revenue_change=delta('revenue'),op_change=op,op_margin_change=delta('op_margin'),gp_effect=gp,sga_face_effect=sg,other_operating_effect=other,bad_debt_effect=bd,other_sga_effect=os,other_operating_ex_bad_debt_effect=ot,bridge_residual=op-gp-sg-other,split_bridge_residual=op-gp-bd-os-ot,gp_revenue_scale_effect=delta('revenue')*div(a.gp,a.revenue),gp_margin_effect=b.revenue*(div(b.gp,b.revenue)-div(a.gp,a.revenue)),bad_debt_split_available=bool(pd.notna(bd) and pd.notna(os)),sga_missing=bool(pd.isna(a.sga_expense) or pd.isna(b.sga_expense)),note='Accounting identities, not causes; SGA positive cost; bad debt appears once; NA never zero'))
 return pd.DataFrame(rows)

