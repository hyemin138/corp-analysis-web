from research.a_company.preprocessing.legacy_extract import ROOT, OUT, OLD, source_path, tables, norm, number, amounts, decode
from pathlib import Path
import csv, json, re, hashlib, platform, sys
from datetime import datetime, timezone

CO={'taewoong':'태웅로직스','hansol':'한솔로지스틱스','intergis':'인터지스','kctc':'KCTC'}
PL={'revenue':r'^(?:수익|매출액)', 'cogs':r'^매출원가', 'gp':r'^매출총이익$',
 'sga_face':r'^판매비와관리비', 'op':r'^영업이익', 'net_income':r'^당기순이익(?:\(손실\))?$'}
BS={'assets':r'^자산총계$', 'current_assets':r'^유동자산$', 'noncurrent_assets':r'^비유동자산$',
 'current_liabilities':r'^유동부채$', 'liabilities':r'^부채총계$', 'equity':r'^자본총계$',
 'ar_statement':r'^(?:매출채권|단기매출채권)', 'cash':r'^현금및현금성자산(?:\(|$)',
 'ppe':r'^유형자산(?:\(|$)', 'rou_assets_face':r'^사용권자산(?:\(|$)', 'contract_assets':r'^계약자산(?:\(|$)'}
SGA={'salary_sga':r'^급여(?:,판관비)?$', 'retirement_sga':r'^퇴직급여', 'welfare_sga':r'^복리후생비',
 'depreciation_sga':r'^감가상각비', 'amortization_sga':r'^무형자산상각비',
 'rou_depreciation_sga':r'^사용권자산상각비', 'bad_debt':r'^대손상각비'}

# CFS table indices, newest displayed comparable edition selected where available.
ANNUAL={
 'taewoong':[(2020,'taewoong_2021',90,92,96,1),(2021,'taewoong_2023_cfs',1,3,7,2),
   (2022,'taewoong_2023_cfs',1,3,7,1)]+[(y,'taewoong_fy',106,108,112,2025-y) for y in (2023,2024,2025)],
 'hansol':[(2020,'hansol_2022_cfs',1,3,7,2),(2021,'hansol_2023',64,66,70,2),
   (2022,'hansol_2023',64,66,70,1)]+[(y,'hansol_fy_cfs',1,3,7,2025-y) for y in (2023,2024,2025)],
 'intergis':[(2020,'intergis_2021_agm',25,27,33,1),(2021,'intergis_2023',83,85,91,2),
   (2022,'intergis_2023',83,85,91,1)]+[(y,'intergis_fy_cfs',1,3,9,2025-y) for y in (2023,2024,2025)],
 'kctc':[(2020,'kctc_2020',100,102,106,0),(2021,'kctc_2023',123,125,129,2),
   (2022,'kctc_2023',123,125,129,1)]+[(y,'kctc_fy_cfs',1,3,7,2025-y) for y in (2023,2024,2025)],
}
NOTES={
 'taewoong':{2020:('taewoong_2021',222,1),2021:('taewoong_2021',222,0),2022:('taewoong_2023_notes',144,1),
  2023:('taewoong_2023_notes',144,0),2024:('taewoong_fy',596,0),2025:('taewoong_fy',593,0),
  '2026M9':('taewoong_q3_notes',198,1),'2025M9':('taewoong_q3_notes',198,3)},
 'hansol':{2021:('hansol_2022_notes',142,1),2022:('hansol_2023',189,1),2023:('hansol_2023',189,0),
  2024:('hansol_fy_notes',148,1),2025:('hansol_fy_notes',148,0),
  '2026M9':('hansol_q3_notes',115,1),'2025M9':('hansol_q3_notes',115,3)},
 'intergis':{2022:('intergis_2023',239,1),2023:('intergis_2023',239,0),2024:('intergis_fy_notes',533,0),
  2025:('intergis_fy_notes',530,0),'2026M9':('intergis_q3_notes',94,1),'2025M9':('intergis_q3_notes',94,3)},
 'kctc':{2020:('kctc_2020',248,0),2022:('kctc_2023',274,1),2023:('kctc_2023',274,0),
  2024:('kctc_fy_notes',537,0),2025:('kctc_fy_notes',534,0),
  '2026M9':('kctc_q3_notes',220,1),'2025M9':('kctc_q3_notes',223,1)},
}

def write_csv(path,records):
 keys=list(dict.fromkeys(k for r in records for k in r))
 with path.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(records)

def json_write(path,obj): path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def registry():
 records={}
 for r in json.loads((OUT/'access_log.json').read_text(encoding='utf-8')):
  r=dict(r);s=r['source_id']
  if r['status']=='failed':continue
  p=source_path(s);r['recorded_sha256']=r['sha256'];r['sha256']=sha(p)
  if r['sha256']!=r['recorded_sha256']:raise ValueError('Recorded disclosure SHA differs: '+s)
  if 'kind.krx' in r['url']:
   dt=re.search(r'/external/(\d{4})/(\d{2})/(\d{2})/',r['url']);r['filed']='-'.join(dt.groups())
  else:
   rc=re.search(r'rcpNo=(\d{8})',r['url']).group(1);r['filed']=f'{rc[:4]}-{rc[4:6]}-{rc[6:]}'
  r['edition']='annual_business_report' if '_agm' not in s else 'shareholder_meeting_attachment_preliminary_risk'
  r['path']=str(p.relative_to(ROOT)).replace('\\','/')
  r['local_file_mtime_utc']=datetime.fromtimestamp(p.stat().st_mtime,timezone.utc).isoformat()
  r['selection']='candidate'
  if s=='kctc_2022_agm':r['selection']='excluded_wrong_issuer_search_false_positive'
  records[s]=r
 for r in csv.DictReader((OLD/'sources/finance_sources.csv').open(encoding='utf-8-sig')):
  if not r['file'].startswith('finance_') or not r['file'].endswith('.html'):continue
  s=r['file'][8:-5];p=source_path(s)
  if sha(p)!=r['sha256']:raise ValueError('Recorded finance source SHA differs: '+s)
  records[s]=dict(source_id=s,url=r['url'],filed=r['filed'],retrieved_utc=r['retrieved_utc'],
    path='sources/'+r['file'],sha256=sha(p),recorded_sha256=r['sha256'],bytes=p.stat().st_size,
    edition='annual_business_report' if '_fy' in s else 'quarterly_report',status='reused_predecessor_read_only',selection='candidate')
 return records

def extract_value(s,ti,pat,col):
 hits=[]
 for ri,r in enumerate(tables(s)[ti]):
  labels=r[:2] if len(r)>2 and not amounts(r[:2]) else r[:1]
  if any(re.search(pat,norm(x)) for x in labels):hits.append((ri,r))
 if len(hits)!=1: return None, f'row_match_count={len(hits)}'
 ri,r=hits[0]; vals=amounts(r)
 if len(vals)<=col:return None,'period_column_missing_or_blank'
 ci,v=vals[col]
 return dict(table_index_0=ti,row_index_0=ri,cell_index_0=ci,row_label=r[0],raw_row=' | '.join(r),
   raw_amount=r[ci],raw_value=v,column_header=' | '.join(tables(s)[ti][0]),amount_column_index_0=col),''

def build():
 OUT.mkdir(parents=True,exist_ok=True);reg=registry(); evidence=[];missing=[];panel=[]
 def put(p,metric,s,ti,pat,col,mult=1,required=False):
  hit,why=extract_value(s,ti,pat,col)
  if hit is None:
   missing.append(dict(company=p['company'],period=p['period'],metric=metric,source_id=s,table_index_0=ti,reason=why))
   if required:raise ValueError((p['company'],p['period'],metric,s,ti,why))
   return
  v=hit['raw_value']*mult;p[metric]=v
  if metric=='ar_statement':
   p['ar_account_label']=hit['row_label']
   p['ar_scope']='trade plus other current receivables; not pure AR' if '기타' in hit['row_label'] else 'face statement trade receivable; KCTC includes contract assets per notes' if p['company_id']=='kctc' else 'face statement trade receivable; net basis checked in notes for recent Taewoong'
  meta=reg[s];meta['selection']='selected'
  evidence.append(dict(company=p['company'],period=p['period'],metric=metric,value_krw=v,scope='consolidated',
    source_id=s,source_path=meta['path'],source_url=meta['url'],source_sha256=meta['sha256'],
    edition=meta['edition'],filed=meta['filed'],retrieved_utc=meta['retrieved_utc'],
    original_unit='KRW' if mult==1 else 'KRW thousand',unit_multiplier=mult,**hit))
 def statement(co,y,s,bs,pl,cf,col,annual=True):
  period=f'FY{y}' if annual else str(y)
  p=dict(company=CO[co],company_id=co,period=period,year=int(str(y)[:4]),period_type='FY' if annual else 'M9',
   months=12 if annual else 9,scope='consolidated',currency='KRW',statement_source_id=s,
   statement_edition=reg[s]['edition'],statement_filed=reg[s]['filed'],as_of_cutoff='2026-11-22',
   ar_scope='statement trade-receivable line; see account label; KCTC includes contract assets',
   depreciation_scope='SGA only; ROU separately disclosed where available')
  for k,pat in PL.items():put(p,k,s,pl,pat,col,required=k!='net_income')
  if bs is not None:
   for k,pat in BS.items():put(p,k,s,bs,pat,col if annual else 0,required=k in ('assets','current_assets','current_liabilities','liabilities','equity','ar_statement'))
  else:
   for k in BS:missing.append(dict(company=p['company'],period=period,metric=k,source_id=s,reason='prior_M9_balance_not_in_current_Q3_comparative; do_not_substitute_FY'))
  put(p,'cfo',s,cf,r'^영업활동(?:으로인한)?현금흐름$',col if annual else (0 if y=='2026M9' else 1),required=True)
  if y in NOTES[co]:
   ns,nt,nc=NOTES[co][y]
   for k,pat in SGA.items():
    # Intergis face statement gives exact won while note is rounded to thousand won.
    if k=='bad_debt' and co=='intergis':continue
    put(p,k,ns,nt,pat,nc,1000)
  else:
   for k in SGA:missing.append(dict(company=p['company'],period=period,metric=k,reason='historical_note_not_acquired_or_not_individually_disclosed'))
  if co=='intergis':put(p,'bad_debt',s,pl,r'^대손(?:상각비|충당금환입)',col,required=True)
  p['sga_comparable']=p['gp']-p['op']
  p['bad_debt_location']='separate operating line; included in SGA note total' if co=='intergis' else 'included in SGA note' if 'bad_debt' in p else 'historical classification unverified; NA'
  p['other_sga']=p['sga_comparable']-p['bad_debt'] if 'bad_debt' in p else None
  assert p['revenue']-p['cogs']==p['gp']
  assert p['sga_comparable']==p['sga_face']+(p.get('bad_debt',0) if co=='intergis' else 0)
  if 'assets'in p:assert p['assets']==p['liabilities']+p['equity']
  for k in ('gp','sga_comparable','op','bad_debt','salary_sga','depreciation_sga','amortization_sga','cfo'):
   p[k+'_pct_revenue']=100*p[k]/p['revenue'] if p.get(k) is not None else None
  p['op_over_gp_pct']=100*p['op']/p['gp'] if p['gp'] else None
  p['current_ratio_pct']=100*p['current_assets']/p['current_liabilities'] if p.get('current_liabilities') else None
  p['ar_over_assets_pct']=100*p['ar_statement']/p['assets'] if p.get('assets') else None
  p['ppe_over_assets_pct']=100*p['ppe']/p['assets'] if p.get('assets') and p.get('ppe') else None
  p['cfo_over_op']=p['cfo']/p['op'] if p['op'] else None
  p['ar_days_closing_proxy']=p['ar_statement']/p['revenue']*(365 if annual else 273) if p.get('ar_statement') else None
  p['ar_days_definition']='closing balance / period revenue * calendar days; not turnover using average AR'
  p['net_working_capital']=p['current_assets']-p['current_liabilities'] if 'current_assets' in p else None
  p['note_complete_core']=all(k in p for k in ('salary_sga','depreciation_sga','bad_debt'))
  p['independent_firm_count']=4
  panel.append(p)
 for co,entries in ANNUAL.items():
  for y,s,bs,pl,cf,col in entries:statement(co,y,s,bs,pl,cf,col)
  s=co+'_q3_cfs'
  for y,col in [('2025M9',3),('2026M9',1)]:
   statement(co,y,s,1 if y=='2026M9' else None,3,9 if co=='intergis' else 7,col,False)
 # Bridge exact arithmetic; rounded note residuals are explicitly retained in other SGA.
 bridge=[]
 for co in CO.values():
  pairs=[(f'FY{y-1}',f'FY{y}') for y in range(2021,2026)]+[('2025M9','2026M9')]
  for a,b in pairs:
   x=next(p for p in panel if p['company']==co and p['period']==a);y=next(p for p in panel if p['company']==co and p['period']==b)
   dg=y['gp']-x['gp'];ds=y['sga_comparable']-x['sga_comparable'];dop=y['op']-x['op']
   db=y['bad_debt']-x['bad_debt'] if 'bad_debt'in x and 'bad_debt'in y else None
   other=ds-db if db is not None else None
   r=dict(company=co,prior=a,current=b,period_type=y['period_type'],unit='KRW; ratios percent',
    revenue_growth_pct=100*(y['revenue']/x['revenue']-1),delta_gp=dg,delta_sga=ds,delta_op=dop,
    gp_effect=dg,total_sga_effect=-ds,bad_debt_effect=-db if db is not None else None,
    other_sga_effect=-other if other is not None else None,identity_residual=dop-(dg-ds),
    bad_debt_decomposition_available=db is not None,interpretation='accounting identity, not causal attribution',
    old_opm=x['op_pct_revenue'],new_opm=y['op_pct_revenue'])
   if db is not None:r['detail_identity_residual']=dop-(dg-db-other)
   bridge.append(r)
 write_csv(OUT/'peer_panel.csv',panel)
 write_csv(OUT/'accounting_bridge.csv',bridge)
 write_csv(OUT/'amount_evidence.csv',evidence)
 write_csv(OUT/'missingness.csv',missing)
 write_csv(OUT/'source_registry.csv',list(reg.values()))
 return panel,bridge,evidence
