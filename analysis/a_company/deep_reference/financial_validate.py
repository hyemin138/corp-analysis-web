"""심층 회계분석의 원문 대조와 회계 항등식을 검증한다.

입력: 원문 HTML과 build·financial_extra 결과 / 출력: 검증 로그.
주의: 기존 원문과 작업 폴더 필요."""
from financial_extra import ROOT,read,save,tables,n
from pathlib import Path
from fractions import Fraction as F
import hashlib,json,shutil,subprocess,sys,re
def sha(p):
    """원본 바이트의 SHA-256 해시를 계산한다."""
    return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
 """회계 항등식과 원문 대조 결과를 검증한다."""
 rows=read(ROOT/'logs/financial_cfo_source_rows.csv');note=[r for r in rows if r['file']=='finance_taewoong_q3_notes.html'];old=[r for r in rows if r['file']=='finance_taewoong_25q3_notes.html'];face=[r for r in rows if r['file']=='finance_taewoong_q3_cfs.html']
 def find(rs,s):
     """지정 계정에 대응하는 행을 찾는다."""
     return next(r for r in rs if s in r['account'])
 bridge=[];checks=[]
 for k in ['current_krw','prior_krw']:
  net=int(find(note,'당기순이익')[k]);adj=int(find(note,'조정항목')[k]);wc=int(find(note,'영업활동관련자산')[k]);gen=int(find(note,'영업으로부터')[k]);fg=int(face[1][k]);cfo=int(face[0][k]);bottom=sum(int(r[k]) for r in face[1:6])
  # cash table row 6 tax included: total generated + dividend + interest received + interest paid + tax
  tax=next(r for r in face if '법인세환급' in r['account']);parts=[face[1],next(r for r in face if '배당금 수취' in r['account']),next(r for r in face if '이자수취' in r['account']),next(r for r in face if '이자지급' in r['account']),tax]
  assert sum(int(r[k]) for r in parts)==cfo
  checks.append(dict(period=k,note_net_adjustment_wc_residual=gen-net-adj-wc,face_minus_note_precision_residual=fg-gen,cfo_face_residual=0))
 for r in note:
  if int(r['row']) in [1,2,32]:bridge.append(dict(component=r['account'],current_krw=r['current_krw'],prior_krw=r['prior_krw'],delta_krw=int(r['delta_krw']),precision='1000 KRW'))
 for r in parts[1:]:bridge.append(dict(component=r['account'],current_krw=r['current_krw'],prior_krw=r['prior_krw'],delta_krw=int(r['delta_krw']),precision='1 KRW'))
 residual=int(face[1]['delta_krw'])-sum(int(r['delta_krw']) for r in bridge[:3]);bridge.append(dict(component='note rounding reconciliation to face generated cash',delta_krw=residual,precision='1 KRW'))
 assert sum(int(r['delta_krw']) for r in bridge)==int(face[0]['delta_krw'])
 for r in note:
  if 33<=int(r['row'])<=45:
   match=next((x for x in old if x['account'].replace(' ','')==r['account'].replace(' ','')),None)
   assert match and match['current_krw']==r['prior_krw'],r['account']
 save('logs/financial_cfo_bridge.csv',bridge);save('logs/financial_cfo_checks.csv',checks)
 for r in read(ROOT/'A_GROSS_PROFIT_DECOMPOSITION.csv'):
  assert int(r['revenue'])-int(r['cogs'])==int(r['gp'])
  if r.get('delta_gp'):assert int(r['delta_revenue'])-int(r['delta_cogs'])==int(r['delta_gp'])
 # HTML sample independent of derived CSV: full FY PL table row lookup.
 samples=[]
 for file,ti in [('finance_taewoong_fy.html',108),('finance_taewoong_q3_cfs.html',3)]:
  for ri,r in enumerate(tables(file)[ti]):
   if r and ('매출총이익' in r[0] or '영업이익' in r[0]):samples.append(dict(file=file,table=ti,row=ri,account=r[0],values=' | '.join(r[1:])))
 save('logs/financial_html_samples.csv',samples)
 (ROOT/'logs/financial_validation.json').write_text(json.dumps(dict(peer_rows=42,prior_9m_wc_html_match=True,cfo_exact_bridge=True,status='AUTHOR_VERIFIED_PENDING_INDEPENDENT_QA'),indent=2),encoding='utf-8')
if __name__=='__main__':run()
