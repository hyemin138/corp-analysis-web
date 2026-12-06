"""기존 분석 작업 폴더에서 A 입력과 공시 원문을 복사한다.

입력: 이전 연구 폴더 / 출력: data/a_legacy/A.
주의: 팀 공유 ZIP만으로 실행할 수 없는 원본 참고 코드다."""
from pathlib import Path
import csv,hashlib,json,shutil
import pandas as pd
R=Path(__file__).resolve().parents[2]/'data'/'a_legacy'; BASE=R.parent; A=R/'A'; V=BASE/'taewoong_ac_cluster_v2'; F=BASE/'taewoong_business_market_rootcause'; G=BASE/'taewoong_global_peer_case_study'
for d in ['inputs','sources','logs','figures','figure_data']: (A/d).mkdir(parents=True,exist_ok=True)
manifest=[]
def sha(p):
    """원본 바이트의 SHA-256 해시를 계산한다."""
    return hashlib.sha256(p.read_bytes()).hexdigest()
def cp(src,dst,url='',filed='',kind='input'):
    """원본을 복사하고 출처 및 해시를 기록한다."""
    dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
    manifest.append(dict(local_path=dst.relative_to(R).as_posix(),original_path=str(src),sha256=sha(dst),bytes=dst.stat().st_size,url=url,filed=filed,kind=kind))
for name in ['financial_panel.csv','selection.csv','source_registry.csv','business_selection_evidence.csv','amount_evidence.csv','legacy_source_links.csv','four_firm_bridge.csv','taewoong_nearest_firms.csv','summary.json']:
    cp(V/'A'/name,A/'inputs'/name)
cp(V/'A/legacy_tables/peer_panel.csv',A/'inputs/legacy_peer_panel.csv')
for name in ['finance_statements.csv','finance_bridges.csv','finance_cash_ar_volume.csv','finance_sga_note.csv','finance_segments.csv','ch123_subsidiary_results.csv','ch123_business_bridge.csv']:
    cp(F/'results'/name,A/'inputs'/name)
cp(F/'sources/finance_sources.csv',A/'inputs/rootcause_finance_sources.csv')
for name in ['korean_metrics.csv','korean_sources.csv','korean_actions.csv']:cp(G/'data'/name,A/'inputs'/name)
for name in ['01_COMPANY_BUSINESS_STRUCTURE.md','02_BUSINESS_ITEMS_AND_CARGO.md','04_FINANCIAL_PROFITABILITY_BRIDGE.md','05_2025_DECLINE_2026_RECOVERY.md','06_COMPETITOR_COMPARISON.md']:
    cp(F/name,A/'inputs/context'/name,kind='prior interpretation; not primary evidence')
cp(G/'KOREAN_CASE_STUDIES.md',A/'inputs/context/KOREAN_CASE_STUDIES.md',kind='prior interpretation; not primary evidence')
ev=pd.read_csv(A/'inputs/amount_evidence.csv',keep_default_na=False)
reg=pd.read_csv(A/'inputs/source_registry.csv',keep_default_na=False)
needed=set(ev.source_id)
business=pd.read_csv(A/'inputs/business_selection_evidence.csv',keep_default_na=False)
needed_paths=set(x.replace('\\','/') for x in business.source_path)
for row in reg.to_dict('records'):
    path=row['path'].replace('\\','/')
    if row['source_id'] in needed or path in needed_paths:
        src=V/path
        if src.is_file():cp(src,A/'sources/v2'/Path(path).relative_to('A'),row['url'],row.get('filed',''),'official cached statement/business')
for row in pd.read_csv(F/'sources/finance_sources.csv',keep_default_na=False).to_dict('records'):
    name=row['file'];src=F/'sources'/name
    if src.is_file() and src.suffix=='.html' and (name.startswith('finance_') and ('news_list' not in name)):
        cp(src,A/'sources/rootcause'/name,row['url'],row['filed'],'official cached statement/business/IR')
# Full FY2025 business texts for main four companies are in finance source registry.
pd.DataFrame(manifest).drop_duplicates('local_path').to_csv(A/'inputs/lineage_manifest.csv',index=False,encoding='utf-8-sig')
print('COPIED',len(manifest),'files',sum(x['bytes'] for x in manifest),'bytes')
print('PANEL',pd.read_csv(A/'inputs/financial_panel.csv').shape)
print(reg[reg.source_id.str.contains('business')][['source_id','filed']].to_string(index=False))
