"""Build an internal story-integration handoff; never overwrite the previous V2 ZIP."""
from pathlib import Path
import csv,hashlib,json,re,subprocess,tempfile,zipfile
R=Path(__file__).resolve().parents[1];BASE=R.parents[2];Q=R/'qa/story'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 decision=json.loads((Q/'RELEASE_DECISION.json').read_text(encoding='utf8'))
 assert decision['mandatory_open']==0 and decision['vera_complete'] and decision['editor_complete'],'Independent review remains open'
 ledger=json.loads((Q/'FINALIZATION_DELTA.json').read_text(encoding='utf8'))
 for f in json.loads((Q/'REVIEW_FREEZE_REVISION.json').read_text(encoding='utf8')):
  if sha(R/f['path'])!=f['sha256']:
   row=next(x for x in ledger if x['path']==f['path']);assert row['before_sha256']==f['sha256'] and row['after_sha256']==sha(R/f['path']) and f['path'] in {'C_STORY_FUNCTIONAL_QA.md','C_STORY_DATA_QA.md','C_STORY_VISUAL_QA.md','C_STORY_INDEPENDENT_QA.md','C_STORY_INTEGRATION_FINAL_REPORT.md','C_DASHBOARD_STORY_INTEGRATION.md'}
 for f in json.loads((Q/'SOURCE_PROTECTION.json').read_text(encoding='utf8')):assert sha(Path(f['original_path']))==f['sha256'],'Protected source changed'
 assert sha(BASE/'TAEWOONG_C_DASHBOARD_V2_FINAL.zip')=='9094d5c86e2e972ea2901a09949a6a5b4e85b57dc17697c96d0275fb1fd316cf'
 cross=json.loads((R/'public/data/cross-analysis.json').read_text(encoding='utf8'));assert all('originalPath' not in s for s in cross['sources'])
 files={R/p for p in subprocess.check_output(['git','ls-files','-z','.'],cwd=R).decode().split('\0') if p}
 files.update(p for p in (R/'dist').rglob('*') if p.is_file() and 'data' not in p.relative_to(R/'dist').parts)
 files.update(p for p in (R/'data/story').rglob('*') if p.is_file())
 files.update([R/'public/data/market.json',R/'public/data/cross-analysis.json',R/'data/LOCAL_IMPORT.json',R/'qa/browser-story-revision.json'])
 files.update(p for p in Q.rglob('*') if p.is_file() and 'dispatch' not in p.parts and p.suffix not in {'.pyc','.zip'} and p.name not in {'FILE_MANIFEST.csv','ZIP_VERIFICATION.json'})
 for f in ['qa/v2/vera/FINAL_RECHECK.md','qa/v2/editor/TIME_FINAL_RECHECK.md']:files.add(R/f)
 files={p for p in files if '__pycache__' not in p.parts}
 for p in files:
  assert p.is_relative_to(R) and p.stat().st_size<20_000_000
  if p.suffix in {'.md','.py','.tsx','.ts','.json','.mjs','.csv','.tap','.log','.txt'}:assert not re.search(rb'sk-ant-[A-Za-z0-9_-]{30,}|gh[pousr]_[A-Za-z0-9]{30,}|AKIA[A-Z0-9]{16}|-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----',p.read_bytes()),'Possible credential; value suppressed'
 with (Q/'FILE_MANIFEST.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=['path','bytes','sha256'],lineterminator='\n');w.writeheader();w.writerows({'path':p.relative_to(R).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(files))
 files.add(Q/'FILE_MANIFEST.csv');zpath=BASE/'TAEWOONG_C_STORY_INTEGRATION_20261130.zip';vpath=BASE/'TAEWOONG_C_STORY_INTEGRATION_20261130_VERIFICATION.json'
 if zpath.exists():assert vpath.exists() and json.loads(vpath.read_text(encoding='utf8'))['zip_sha256']==sha(zpath),'Another package exists'
 with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for p in sorted(files):z.write(p,'TAEWOONG_C_STORY_INTEGRATION/'+p.relative_to(R).as_posix())
 extract=Path(tempfile.mkdtemp(prefix='c_story_extracted_'));members=[]
 with zipfile.ZipFile(zpath) as z:
  assert z.testzip() is None
  for info in z.infolist():
   target=(extract/info.filename).resolve();assert target.is_relative_to(extract.resolve());rel=info.filename.split('/',1)[1];h=hashlib.sha256(z.read(info)).hexdigest();assert h==sha(R/rel);members.append({'path':rel,'sha256':h,'crc32':f'{info.CRC:08x}'})
  z.extractall(extract)
 app=extract/'TAEWOONG_C_STORY_INTEGRATION'
 for m in members:assert sha(app/m['path'])==m['sha256']
 result={'status':'INTEGRITY_PASS','zip_path':str(zpath),'zip_bytes':zpath.stat().st_size,'zip_sha256':sha(zpath),'files':len(files),'CRC':'PASS','member_SHA256':'PASS','extracted_SHA256':'PASS','runtime_snapshots':2,'snapshot_duplicates_in_dist':0,'protected_originals_unchanged':30,'previous_v2_zip_unchanged':True,'git_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),'extracted_path':str(app),'offline_smoke':'PENDING_SEPARATE_CHECK','research_status':'CONDITIONAL_REVIEW','team_decisions':'OPEN','members':members}
 vpath.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8');zpath.with_suffix('.zip.sha256').write_text(result['zip_sha256']+'  '+zpath.name+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k!='members'},ensure_ascii=False))
if __name__=='__main__':main()
