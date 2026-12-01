from pathlib import Path
import csv,json,hashlib,re
from functools import lru_cache
from fractions import Fraction as F
from research.runtime import area_root
ROOT=area_root("a_company")
from research.a_company.preprocessing.html_tables import norm,tables
METRICS=['revenue','cogs','gp','sga_face','op','net_income','assets','liabilities','equity','current_assets','current_liabilities','cfo','ar_statement','ppe','cash','bad_debt']


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def number(s):
 s=s.strip().replace('−','-');neg=s.startswith('(')
 if not s:return None
 if s in ['-','–','—']:return 0
 if neg:s=s[1:-1]
 if not re.fullmatch(r'-?\d[\d,]*(?:\.0+)?',s):raise ValueError(s)
 v=int(s.replace(',','').split('.')[0]);return -v if neg else v


def lab(s):
 s=norm(s);return re.sub(r'^(?:[IVXLC]+|\(?\d+\)?[.)]?)+','',s)


PATS={'revenue':r'^(?:수익\(매출액\)|매출액|영업수익|수익)(?:\(|$)', 'cogs':r'^(?:매출원가|영업비용)(?:\(|$)','gp':r'^매출총(?:이익|손익)(?:\(|$)','sga_face':r'^판매비와관리비(?:\(|$)','op':r'^영업(?:이익|손익)(?:\(|$)','net_income':r'^당기순(?:이익|손익|손실)(?:\(손실\))?(?:\(주[^)]*\))?$','assets':r'^자산총계$','liabilities':r'^부채총계$','equity':r'^자본총계$','current_assets':r'^유동자산$','current_liabilities':r'^유동부채$','cfo':r'^영업활동.*현금흐름$','ar_statement':r'^(?:매출채권|단기매출채권)(?:및|\(|$|,)','ppe':r'^유형자산(?:\(|$)','cash':r'^현금및현금성자산(?:\(|$)'}


def extract(p,rep,fid,company,scope):
 tt=tables(p)
 if not tt:return [],[]
 # Original CFS has separate title/unit tables before each numeric statement.
 bs=1;pl=3;cf=next((i+1 for i,t in enumerate(tt[:-1]) if '현금흐름표' in ''.join(sum(t,[])) and len(t)<9),None)
 if cf is None:raise ValueError(('no cashflow table',p))
 records=[];evidence=[]
 for col in range(3):
  year=rep['year']-col
  rec=dict(company_id=fid,company=company,year=year,period=f'FY{year}',scope=scope,currency='KRW',statement_source_id=p.stem,edition=rep['title'],filed=rep['rcp'][:8],role='')
  for m in METRICS:
   if m=='bad_debt':rec[m]=None;continue
   ti=cf if m=='cfo' else bs if m in ['assets','liabilities','equity','current_assets','current_liabilities','ar_statement','ppe','cash'] else pl
   hits=[(ri,r) for ri,r in enumerate(tt[ti]) if r and re.search(PATS[m],lab(r[0]))]
   if m=='ar_statement':
    start=next((ri for ri,r in enumerate(tt[bs]) if r and lab(r[0])=='유동자산'),-1)
    end=next((ri for ri,r in enumerate(tt[bs]) if ri>start and r and lab(r[0]) in ['비유동자산','자산총계','부채']),len(tt[bs]));hits=[(ri,r) for ri,r in hits if start<ri<end]
   # Sunkwang has SGA expense split; no GP/SGA imputation is used.
   if len(hits)!=1:rec[m]=None;continue
   ri,r=hits[0];ci=col+1
   if len(r)<=ci:rec[m]=None;continue
   unittext=' '.join(sum(tt[ti-1],[]));unit='백만원' if '백만원' in unittext else '천원' if '천원' in unittext else '원' if '단위 : 원' in unittext or '단위:원' in unittext else None
   if unit is None:raise ValueError(('unmapped unit',p,ti,unittext))
   mult={'원':1,'천원':1000,'백만원':1000000}[unit];v=number(r[ci]);rec[m]=None if v is None else v*mult
   if v is not None:evidence.append(dict(company_id=fid,company=company,year=year,metric=m,value_krw=v*mult,scope=scope,source_id=p.stem,source_path=str(p.relative_to(ROOT)).replace('\\','/'),source_url=rep['sections']['cfs' if scope=='consolidated' else 'separate']['url'],source_sha256=sha(p),filed=rep['rcp'][:8],edition=rep['title'],original_unit=unit,unit_multiplier=mult,table_index_0=ti,row_index_0=ri,cell_index_0=ci,row_label=r[0],raw_amount=r[ci],raw_row=' | '.join(r),column_header=' | '.join(tt[ti][0]),period_header=' | '.join(sum(tt[ti-1],[]))))
  records.append(rec)
 return records,evidence

