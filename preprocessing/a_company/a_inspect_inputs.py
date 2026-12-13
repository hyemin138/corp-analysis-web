"""공시 원문과 사업 분류를 점검한다.

입력: data/a_legacy/A/inputs 및 sources / 출력: 콘솔.
주의: 별도 보관 공시 HTML 필요."""
from pathlib import Path
import re,sys,io
from lxml import html
import pandas as pd
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
R=Path(__file__).resolve().parents[2]/'data'/'a_legacy';A=R/'A'


def doc(p):
 """보관 공시 HTML을 파싱한다."""
 b=p.read_bytes(); enc='cp949' if re.search(br'charset\s*=\s*["\x27]?(?:euc-kr|ks_c_5601|cp949)',b[:3000],re.I) else 'utf-8'
 return html.fromstring(b.decode(enc))


def text(p):
    """공시 본문을 검색용 문자열로 변환한다."""
    return ' '.join(' '.join(doc(p).itertext()).split())


if __name__=='__main__':
 p=pd.read_csv(A/'inputs/financial_panel.csv')
 print(p[p.cogs<0][['company_id','year','revenue','cogs','gp','sga_face','op']].to_string(index=False))
 b=pd.read_csv(A/'inputs/business_selection_evidence.csv')
 for c in ['sebang','dongbang','hanjin','hanex','cj','sunkwang','yusung','glovis','hmm','panocean','klcs','kss','heung']:
  q=b[b.company_id==c].iloc[0];t=text(A/'sources/v2'/Path(q.source_path.replace('\\','/')).relative_to('A'))
  print('\nBUSINESS',c)
  for kw in ['사업의 개요','주요 제품','포워딩','국제','유통','매출액','생산설비']:
   m=re.search(kw,t)
   if m:print(kw,t[max(0,m.start()-30):m.start()+600])
 for c in ['taewoong','hansol','intergis','kctc']:
  f=A/'sources/rootcause'/f'finance_{c}_fy_business.html'
  if not f.exists():f=A/'sources/rootcause/finance_taewoong_fy.html'
  t=text(f);print('\nBUSINESS',c)
  for kw in ['사업의 개요','주요 제품','포워딩','국제','지역','주요 고객']:
   m=re.search(kw,t)
   if m: print(kw,t[max(0,m.start()-30):m.start()+850])
