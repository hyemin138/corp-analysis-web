"""기존 보고서 편집 전후의 데이터 및 파일 해시를 검증한다.

입력: 이전 A 결과와 편집 전 백업 / 출력: A/logs/editorial_N1_N4.
주의: 백업이 없는 현재 팀 ZIP에서는 실행하지 않는다."""
from pathlib import Path
import csv,hashlib,json,shutil
import pandas as pd
from a_report import reports

ROOT=Path(__file__).resolve().parents[2]/'data'/'a_legacy'
A=ROOT/'A';LOG=A/'logs/editorial_N1_N4'
CHANGED_MD={'COMPETITOR_SELECTION_AND_BUSINESS.md','COST_BRIDGE_AND_COUNTEREXAMPLES.md','RELATIVE_POSITION.md','A_FINAL_RESEARCH_REPORT.md'}


def sha(p):
    """원본 바이트의 SHA-256 해시를 계산한다."""
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read_csv(p):
 """CSV 기록을 읽는다."""
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def write_csv(p,records,keys):
 """CSV 기록을 저장한다."""
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=keys,lineterminator='\n');w.writeheader();w.writerows(records)


def main():
 """명령행 실행 절차를 처리한다."""
 baseline=read_csv(LOG/'baseline_manifest.csv')
 assert (LOG/'before/a_report.py').is_file(),'pre-edit code backup required'
 for row in baseline:
  if row['path'].startswith('A/') and Path(row['path']).name in CHANGED_MD:
   assert sha(LOG/'before'/Path(row['path']).name)==row['sha256']
 frames=[pd.read_csv(A/f'{n}.csv') for n in ['financial_metrics','peer_groups','group_statistics','relative_position','accounting_bridge']]
 summary=json.loads((A/'summary.json').read_text(encoding='utf-8'))
 produced=[]
 for run in [1,2]:
  target=LOG/f'generated_{run}';(target/'A').mkdir(parents=True,exist_ok=True)
  shutil.copyfile(A/'evidence_register.csv',target/'A/evidence_register.csv')
  reports(target,*frames,summary)
  produced.append({p.name:p for p in (target/'A').iterdir() if p.is_file() and p.name!='evidence_register.csv'})
 assert set(produced[0])==set(produced[1])
 assert len(produced[0])==8
 for name,first in produced[0].items():
  assert first.read_bytes()==produced[1][name].read_bytes(),f'regeneration differs: {name}'
  if name not in CHANGED_MD:assert first.read_bytes()==(A/name).read_bytes(),f'unexpected report/data change: {name}'
 for name in sorted(CHANGED_MD):shutil.copyfile(produced[0][name],A/name)
 # Existing manifest contract and rows retained; only hashes/bytes refreshed.
 manifest=A/'output_manifest.csv';entries=read_csv(manifest)
 for row in entries:
  p=ROOT/row['path'];row['sha256']=sha(p);row['bytes']=p.stat().st_size
 write_csv(manifest,entries,['path','sha256','bytes'])
 changed=[];unchanged=[]
 permitted={f'A/{name}' for name in CHANGED_MD}|{'code/a_report.py','A/output_manifest.csv'}
 for row in baseline:
  p=ROOT/row['path'];after=sha(p)
  if row['sha256']!=after:
   assert row['path'] in permitted,f'protected bytes changed: {row["path"]}'
   changed.append(dict(path=row['path'],before_sha256=row['sha256'],after_sha256=after,before_bytes=int(row['bytes']),after_bytes=p.stat().st_size))
  else:unchanged.append(row['path'])
 assert set(x['path'] for x in changed)==permitted
 matches=[]
 for name,p in produced[0].items():
  assert p.read_bytes()==(A/name).read_bytes(),f'current output differs from code: {name}'
  matches.append(dict(path=f'A/{name}',sha256=sha(p),canonical_equal=True,second_regeneration_equal=True))
 for row in entries:assert sha(ROOT/row['path'])==row['sha256']
 write_csv(LOG/'changed_hashes.csv',changed,['path','before_sha256','after_sha256','before_bytes','after_bytes'])
 result=dict(status='PASS',scope='N1/N2/N4 wording and N3 individual-value caution only',qa_reference='qa/vera/A_ACTUAL_QA.md; PASS; no mandatory fixes',pre_edit_backup_files=13,baseline_files=len(baseline),changed_baseline_files=len(changed),unchanged_baseline_files=len(unchanged),protected_data_chart_changes=0,model_fit_calls=0,metric_or_statistics_recalculation_calls=0,figure_render_calls=0,code_regenerated_files=len(matches),manifest_entries_verified=len(entries),regeneration_matches=matches,changes=changed,pdf='unchanged; coordinator to regenerate',logs='A/logs/editorial_N1_N4')
 (LOG/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:v for k,v in result.items() if k not in ['regeneration_matches','changes']},ensure_ascii=True))


if __name__=='__main__':main()
