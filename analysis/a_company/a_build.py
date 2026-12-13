"""재무지표·비교군·영업이익 분해와 근거 자료 생성.

입력: data/a_legacy/A/inputs 및 sources / 출력: A와 dashboard.
주의: 원본 연구의 실행 구조이며 공시 원문 등 추가 입력이 필요하다."""
from pathlib import Path
from functools import lru_cache
import argparse,hashlib,json,math,re
import numpy as np
import pandas as pd
from lxml import html
ROOT=Path(__file__).resolve().parents[2]/'data'/'a_legacy'; INPUT=ROOT/'A/inputs'; SOURCE=ROOT/'A/sources'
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
GROUP_NAMES={'direct':'직접 사업중첩','adjacent':'인접 물류','direct_adjacent':'직접+인접','all_primary':'전체 primary','core_four_sensitivity':'직접 핵심4 민감도'}


def read(name):
    """지정한 입력 자료를 읽는다."""
    return pd.read_csv(INPUT/name,keep_default_na=True)


def sha(p):
    """원본 바이트의 SHA-256 해시를 계산한다."""
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def json_safe(x):
 """JSON에 저장할 수 있도록 결측값을 변환한다."""
 if isinstance(x,dict):return {str(k):json_safe(v) for k,v in x.items()}
 if isinstance(x,(list,tuple)):return [json_safe(v) for v in x]
 if isinstance(x,(np.integer,)):return int(x)
 if isinstance(x,(np.floating,float)):return None if not math.isfinite(x) else float(x)
 if pd.isna(x):return None
 return x


def js(path,obj):
    """JSON 산출물을 저장한다."""
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(json_safe(obj),ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')


def save(path,frame):
 """분석 결과 CSV를 저장한다."""
 path.parent.mkdir(parents=True,exist_ok=True)
 frame.to_csv(path,index=False,encoding='utf-8-sig',lineterminator='\n',float_format='%.15g',na_rep='')


def div(a,b):
    """분모가 양수일 때만 비율을 계산한다."""
    return a/b if pd.notna(a) and pd.notna(b) and b>0 else np.nan


def amount(s):
 """공시 금액 표기를 해석한다."""
 s=str(s).strip().replace('−','-')
 if s in ['-','–','—']:return 0
 if not s or s.lower() in ['nan','na']:return None
 if s.startswith('(') and s.endswith(')'):s='-'+s[1:-1]
 s=s.replace(',','')
 return int(float(s)) if re.fullmatch(r'-?\d+(?:\.0+)?',s) else None


@lru_cache(None)
def document(p):
 """공시 HTML 문서를 읽는다."""
 b=Path(p).read_bytes();enc='cp949' if re.search(br'charset\s*=\s*["\x27]?(?:euc-kr|ks_c_5601|cp949)',b[:3000],re.I) else 'utf-8'
 return html.fromstring(b.decode(enc))


@lru_cache(None)
def tables(p):
    """공시 HTML에서 표를 추출한다."""
    return [[[' '.join(' '.join(c.itertext()).split()) for c in row.xpath('./td|./th')] for row in t.xpath('./tr|./thead/tr|./tbody/tr|./tfoot/tr')] for t in document(p).xpath('//table')]


def source_path(old):
    """기존 출처 경로를 보관 원문 위치에 연결한다."""
    return ROOT/'A/sources/v2'/Path(str(old).replace('\\','/')).relative_to('A')


def freeze():
    """동결된 기업 분류 기준을 읽는다."""
    return json.loads((INPUT/'business_classification.json').read_text(encoding='utf-8'))


def peer_table():
 """비교기업의 분류와 분석 포함 여부를 정리한다."""
 sel=read('selection.csv');cl=freeze()['classes'];sel['business_class']=sel.company_id.map(cl).fillna('excluded')
 sel['stock_code']=sel.stock_code.map(lambda v:str(int(v)).zfill(6) if pd.notna(v) else '')
 sel.loc[sel.role=='auxiliary','business_class']='auxiliary_industry'
 sel['analysis_included']=(sel.fit_eligible==True)&sel.role.isin(['primary','auxiliary'])
 sel['classification_uncertain']=sel.company_id.isin(freeze()['boundary_uncertain'])
 sel['same_tender_customer_proven']=False;sel['market_share_proven']=False
 sel['class_basis']='official_business_overlap; see evidence_register business rows; not financial distance'
 return sel


def build_metrics():
 """기간과 회계 범위를 구분해 재무지표를 계산한다."""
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


def group_statistics(metrics):
 """비교군별 중앙값·분위수와 태웅의 상대 위치를 계산한다."""
 p=metrics[(metrics.period_type=='FY')&(metrics.role=='primary')];peers=peer_table();classes=freeze()['classes'];rows=[];pos=[]
 groups={'direct':[c for c,v in classes.items() if v=='direct'],'adjacent':[c for c,v in classes.items() if v=='adjacent'],'direct_adjacent':[c for c,v in classes.items() if v in ['direct','adjacent']],'all_primary':[c for c,v in classes.items() if v!='target'],'core_four_sensitivity':freeze()['core_four_sensitivity']}
 for year in range(2020,2026):
  t=p[(p.company_id=='taewoong')&(p.year==year)].iloc[0]
  for group,ids in groups.items():
   for metric,(label,unit,formula) in METRICS.items():
    if metric=='ar_revenue_closing':continue
    d=p[(p.company_id.isin(ids))&(p.year==year)][['company_id','company',metric]].dropna(subset=[metric]);v=d[metric];n=len(v);target=t[metric]
    row=dict(group=group,year=year,metric=metric,label=label,unit=unit,group_n=len(ids),valid_n=n,median=v.median() if n>=5 else np.nan,q1=v.quantile(.25) if n>=5 else np.nan,q3=v.quantile(.75) if n>=5 else np.nan,min=v.min() if n else np.nan,max=v.max() if n else np.nan,individual_values=json.dumps({r['company_id']:float(r[metric]) for r in d.to_dict('records')},ensure_ascii=False),quantile_policy='linear; only n>=5',source='A/financial_metrics.csv')
    rows.append(row)
    rank=1+int((v>target).sum()) if n>=3 and pd.notna(target) else np.nan
    pos.append(dict(group=group,year=year,metric=metric,group_n=len(ids),valid_n=n,taewoong_value=target,rank_high_first=rank,rank_denominator=n+1 if pd.notna(rank) else np.nan,rank_label=f'{n+1}개 중 {int(rank)}위' if pd.notna(rank) else 'NA: n<3 or target missing',above_peer_count=int((v<target).sum()) if pd.notna(target) else np.nan,below_peer_count=int((v>target).sum()) if pd.notna(target) else np.nan,equal_peer_count=int((v==target).sum()) if pd.notna(target) else np.nan,target_minus_median=target-row['median'],interpretation='Observed high-value rank; not percentile or desirability score'))
 return pd.DataFrame(rows),pd.DataFrame(pos)


def bridges(m):
 """영업이익 변화를 회계 항목으로 분해한다."""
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


def evidence_register():
 """계정별 공시 원문 근거를 연결한다."""
 e=read('amount_evidence.csv').fillna('');rows=[]
 for ix,r in e.iterrows():
  pp=source_path(r.source_path)
  filed=str(r.filed);y=r.get('year','');period=str(r.period) or ('FY'+str(y))
  rows.append(dict(evidence_id=f'CELL{ix+1:04}',company_id=r.company_id,kind='financial_cell',claim=r.metric,report_period=period,published_date=filed,url=r.source_url,source_path=pp.relative_to(ROOT).as_posix(),source_sha256=r.source_sha256,locator=f"table[{r.table_index_0}] row[{r.row_index_0}] cell[{r.cell_index_0}]",excerpt=str(r.raw_row),value_krw=r.value_krw,verified='cached_official_original; raw-cell tests',source_id=r.source_id))
 br=read('business_selection_evidence.csv');fr=read('rootcause_finance_sources.csv');sel=peer_table()
 for c in sel[sel.analysis_included].company_id:
  name=sel[sel.company_id==c].company.iloc[0]
  if c in ['taewoong','hansol','intergis','kctc']:
   filename=f'finance_{c}_fy_business.html' if c!='taewoong' else 'finance_taewoong_fy.html';path=SOURCE/'rootcause'/filename
   rr=fr[fr.file==filename].iloc[0];url=rr.url;filed=rr.filed
  else:
   rr=br[br.company_id==c].iloc[0];path=source_path(rr.source_path);url=rr.source_url
   match=re.search(r'rcpNo=(\d{8})',url);filed=match.group(1) if match else ''
  txt=' '.join(' '.join(document(str(path)).itertext()).split())
  for j,kw in enumerate(['사업의 개요','주요 제품','포워딩','국제','지역','설비','주요 고객','매출액']):
   mt=re.search(kw,txt)
   if not mt:continue
   start=mt.start();excerpt=txt[start:start+1000]
   rows.append(dict(evidence_id=f'BIZ_{c}_{j}',company_id=c,kind='business_detail',claim=kw,report_period='FY2025',published_date=filed,url=url,source_path=path.relative_to(ROOT).as_posix(),source_sha256=sha(path),locator=f'normalized text characters {start}:{start+len(excerpt)}; II business content',excerpt=excerpt,value_krw='',verified='cached official original inspected',source_id=path.stem))
 # M9 tables and recent accounting/AR details, with original row locations.
 for fname in ['finance_statements.csv','finance_cash_ar_volume.csv','finance_sga_note.csv','finance_segments.csv']:
  df=read(fname).fillna('')
  for ix,r in df.iterrows():
   refs=[str(r.get(k,'')) for k in ['source','bad_debt_source'] if r.get(k,'')]
   for ki,ref in enumerate(refs):
    sid=ref.split('#')[0].split(' minus ')[0];filename=f'finance_{sid}.html';hit=fr[fr.file==filename]
    if not len(hit):continue
    rr=hit.iloc[0];path=SOURCE/'rootcause'/filename
    coid={'태웅로직스':'taewoong','한솔로지스틱스':'hansol','인터지스':'intergis','KCTC':'kctc'}.get(str(r.get('company','taewoong')),str(r.get('company','taewoong')))
    short_period=str(r.get('period',''));full_period={'FY24':'FY2024','FY25':'FY2025','25M9':'2025M9','26M9':'2026M9','25Q3':'2025Q3','26Q3':'2026Q3','25H1':'2025H1','26H1':'2026H1'}.get(short_period,short_period)
    rows.append(dict(evidence_id=f'SUP_{fname[:-4]}_{ix}_{ki}',company_id=coid,kind='M9_or_accounting_detail',claim=str(r.get('metric',r.get('expense','statement_or_segment'))),report_period=full_period,published_date=rr.filed,url=rr.url,source_path=path.relative_to(ROOT).as_posix(),source_sha256=sha(path),locator=ref,excerpt=json.dumps(r.to_dict(),ensure_ascii=False),value_krw=r.get('value',r.get('krw','')),verified='cached official; independent source table checks',source_id=sid))
 # IR explanation: company statements are attributed, not causal estimates.
 for filename in ['finance_company_news_25fy.html','finance_company_news_26q3.html']:
  rr=fr[fr.file==filename].iloc[0];path=SOURCE/'rootcause'/filename;txt=' '.join(' '.join(document(str(path)).itertext()).split())
  for i,kw in enumerate(['해상','충당','고객','영업이익']):
   mt=re.search(kw,txt)
   if mt:rows.append(dict(evidence_id=f'IR_{filename}_{i}',company_id='taewoong',kind='company_explanation_not_causal_estimate',claim=kw,report_period='FY2025' if '25fy' in filename else '2026M9',published_date=rr.filed,url=rr.url,source_path=path.relative_to(ROOT).as_posix(),source_sha256=sha(path),locator=f'normalized text character {mt.start()}',excerpt=txt[max(0,mt.start()-100):mt.start()+500],value_krw='',verified='official company attributed explanation',source_id=path.stem))
 return pd.DataFrame(rows)


def build_summary(m,stats,pos,b):
 """재무진단의 핵심 결과를 요약한다."""
 t=m[(m.company_id=='taewoong')&(m.period_type=='FY')];latest=t[t.year==2025].iloc[0]
 p25=pos[(pos.year==2025)&(pos.group.isin(['direct','adjacent','all_primary','direct_adjacent','core_four_sensitivity']))&pos.metric.isin(['revenue_growth','asset_turnover_average','op_margin','cfo_margin'])]
 counter=m[(m.period_type=='FY')&(m.role=='primary')&(m.year>2020)].copy()
 counter['case']=np.select([(counter.revenue_change>0)&(counter.op_change<0),(counter.revenue_change<0)&(counter.op_change>0)],['revenue_up_op_down','revenue_down_op_up'],default='other')
 return dict(schema_version='a_research_v3.1',status='executed; independent output QA pending',research_type='retrospective descriptive comparative; known v2 outcomes',model_fit_calls=0,as_of='2026-11-23',sample=dict(input_panel_rows=129,eligible_primary=11,auxiliary=6,annual_rows=int((m.period_type=='FY').sum()),m9_rows=int((m.period_type=='M9').sum()),m9_firms=4,comparison_excludes_target=True),n_by_class=freeze()['n_by_class_excluding_target'],classification=freeze(),taewoong_fy2025=latest.to_dict(),latest_relative_position=p25.to_dict('records'),annual_relative_position=pos[pos.metric.isin(['revenue_growth','asset_turnover_average','op_margin','cfo_margin'])].to_dict('records'),taewoong_2024_25_bridge=b[(b.company_id=='taewoong')&(b.period_type=='FY')&(b.year==2025)].to_dict('records')[0],m9_individual=m[m.period_type=='M9'][['company_id','company','period','revenue','op','gp_margin','op_margin','cfo_margin','revenue_growth','cfo','bad_debt']].to_dict('records'),counterexamples=counter[counter.case!='other'][['company_id','company','year','case','revenue_growth','revenue_change','op_change','op_margin','cfo_margin']].to_dict('records'),limitations=['No FY2019: FY2020 growth/average-balance metrics NA','M9 no ROA/ROE/turnover; only 4 companies; no pooled median n3','Quantiles require n>=5, observed rank n>=3; never percentile','Interest expense and interest coverage NA, never zero','Mixed AR definitions: no cross-firm DSO ranking','Auxiliary and separate statements excluded from primary statistics','SGA face missing for Yusung FY2023-25: no fabricated accounting decomposition','Business overlap is not same tender/customer or market share; direct boundary uncertain','Financial distance is frozen auxiliary; no homogeneous cluster claim','Consolidation changes, gross/net revenues, ROU and customer mix limit comparability'],artifacts=dict(metrics='A/financial_metrics.csv',groups='A/peer_groups.csv',statistics='A/group_statistics.csv',relative='A/relative_position.csv',bridge='A/accounting_bridge.csv',evidence='A/evidence_register.csv',figures='A/figure_data',contract='dashboard/a_contract.json'),definitions={k:dict(label=v[0],unit=v[1],formula=v[2]) for k,v in METRICS.items()})


def main(output_root=None):
 """명령행 실행 절차를 처리한다."""
 out=Path(output_root) if output_root else ROOT;ao=out/'A';ao.mkdir(parents=True,exist_ok=True)
 m=build_metrics();g=peer_table();stats,pos=group_statistics(m);b=bridges(m);e=evidence_register();summary=build_summary(m,stats,pos,b)
 summary['new_findings']={
  'business':'Direct6/adjacent2/industry2; boundary KCTC/Hanex uncertain, core4 sensitivity; overlap not shared-tender or share proof',
  'growth_turnover':'FY2025 both metrics rank 2 among 7 direct, 9 direct+adjacent, 11 primary observations; FY2023 growth -42% ranks 11/11',
  'op_margin':'FY2020-24 all above primary median, FY2025 0.2014% rank10/11: recent deterioration, not persistent long-run weakness',
  'cfo':'FY2025 2.7088% below direct/primary medians, but between adjacent companies; FY2022 9.91% ranks2/11, so weakness not universal',
  'bridge':'FY2025 OP -38.573bn KRW = GP -13.960bn - bad debt 11.492bn - other SGA 13.120bn; accounting contributions, not causal estimates',
  'counterexamples_2025':'Revenue up OP down: Taewoong, Intergis, KCTC, Dongbang, CJ; revenue down OP up: Hansol, Sebang',
  'm9':'2026M9 OP recovery 5.515bn→22.246bn with GPM decline and CFO 7.903bn→-16.168bn; OPM still below each of three comparators',
  'distance':'Frozen six-variable similarity only; no new fit, cluster search or homogeneous business-peer inference'
 }
 for name,df in [('financial_metrics',m),('peer_groups',g),('group_statistics',stats),('relative_position',pos),('accounting_bridge',b),('evidence_register',e),('variable_definitions',pd.DataFrame([dict(variable=k,label=v[0],unit=v[1],formula=v[2],missing_policy='NA retained; denominator positive; FY2020 average/growth NA; M9 no balance metrics') for k,v in METRICS.items()]))]:save(ao/f'{name}.csv',df)
 missing=m.groupby(['role','period_type'])[list(METRICS)].agg(lambda x:int(x.isna().sum())).reset_index();save(ao/'missingness.csv',missing)
 coverage=[]
 for (role,kind,year),dd in m.groupby(['role','period_type','year']):
  for key in METRICS:coverage.append(dict(role=role,period_type=kind,year=int(year),metric=key,total_n=len(dd),valid_n=int(dd[key].notna().sum()),missing_n=int(dd[key].isna().sum())))
 save(ao/'metric_coverage.csv',pd.DataFrame(coverage))
 from a_figures import render
 figure_list=render(m,stats,pos,b,out);summary['figures']=figure_list
 js(ao/'summary.json',summary)
 for name,df in [('financial_metrics',m),('group_statistics',stats),('relative_position',pos),('peer_groups',g),('accounting_bridge',b)]:save(out/'dashboard'/f'a_{name}.csv',df)
 js(out/'dashboard/a_summary.json',summary)
 schemas={
  'a_financial_metrics.csv':dict(primary_key=['company_id','period'],columns=list(m.columns),period_key='period_type must accompany all chart filters',amount_columns=RAW,ratio_columns=list(METRICS),denominator_columns=['prior_revenue','prior_op','prior_assets','prior_equity','average_assets','average_equity']),
  'a_group_statistics.csv':dict(primary_key=['group','year','metric'],columns=list(stats.columns),n_semantics='group_n fixed members excludes target; valid_n nonmissing metric observations',quantile_null='n<5'),
  'a_relative_position.csv':dict(primary_key=['group','year','metric'],columns=list(pos.columns),rank_semantics='1=highest observed value; denominator valid_n+1 includes target; null if peers n<3 or target NA'),
  'a_peer_groups.csv':dict(primary_key=['company_id'],columns=list(g.columns),stock_code='six-digit string; preserve leading zero',classification='official overlap analytic label; classification_uncertain marks boundary; no tender/share proof'),
  'a_accounting_bridge.csv':dict(primary_key=['company_id','to_period'],columns=list(b.columns),identity='op_change=gp_effect+sga_face_effect+other_operating_effect; split uses bad_debt_effect+other_sga_effect+other_operating_ex_bad_debt_effect exactly once')
 }
 js(out/'dashboard/a_contract.json',dict(schema_version='a_dashboard_v3.1',source='A/summary.json',root_keys=list(summary),units='KRW for amounts; ratios as fractions unless explicitly ratio/times; charts percent and KRW 100m',null_policy='CSV blank/JSON null = unavailable, never zero',filters=dict(period_type=['FY','M9'],role=['primary','auxiliary'],groups=list(GROUP_NAMES)),rules=['Do not mix FY and M9','Target excluded from statistics; rank denominator=valid peers+1','No quantiles when valid_n<5; no rank valid_n<3','No business class from financial distance','No DSO company ranking','other_operating_items separate from SGA'],files=schemas,figures=figure_list))
 from a_report import reports
 reports(out,m,g,stats,pos,b,summary)
 products=[p for base in [ao,out/'dashboard'] for p in base.rglob('*') if p.is_file() and ('inputs' not in p.parts) and ('sources' not in p.parts) and ('logs' not in p.parts) and p.name not in ['output_manifest.csv','DESIGN.md','QA_DESIGN_RESPONSE.md'] and (base==ao or p.name.startswith('a_'))]
 save(ao/'output_manifest.csv',pd.DataFrame([dict(path=p.relative_to(out).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(products)]))
 print(json.dumps(dict(metrics_rows=len(m),groups=len(g),group_stat_rows=len(stats),relative_rows=len(pos),bridges=len(b),evidence=len(e),figures=len(figure_list),model_fit_calls=0),ensure_ascii=False))
 return summary


if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--output-root',type=Path);args=parser.parse_args();main(args.output_root)
