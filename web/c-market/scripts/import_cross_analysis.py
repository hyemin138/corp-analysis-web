"""Project verified team CSVs into a private review snapshot; never collect or fit models."""
from pathlib import Path
import argparse,csv,hashlib,json,re,shutil,statistics
R=Path(__file__).resolve().parents[1]
FILES={
 'quarterly':'05_ABC_BC_CROSS/core/abc_quarterly_cross.csv',
 'annual':'05_ABC_BC_CROSS/core/abc_annual_cross.csv',
 'monthly':'05_ABC_BC_CROSS/core/bc_monthly_cross.csv',
 'abcCorrelations':'05_ABC_BC_CROSS/analysis_results/abc_reference_correlation.csv',
 'monthlyCorrelations':'05_ABC_BC_CROSS/analysis_results/bc_reference_correlation.csv',
 'periods':'05_ABC_BC_CROSS/analysis_results/bc_period_compare.csv',
 'tests':'05_ABC_BC_CROSS/analysis_results/margin_corr_9indicators_tests.csv',
 'lags':'05_ABC_BC_CROSS/analysis_results/margin_corr_lag_sensitivity.csv',
 'sensitivity':'05_ABC_BC_CROSS/analysis_results/volatility_outlier_sensitivity.csv',
 'countrySet':'05_ABC_BC_CROSS/core/suez_route_country_set.csv',
 'countryMap':'02_B_INDUSTRY/core/country_region_map.csv',
 'bSummary':'02_B_INDUSTRY/analysis_results/b_analysis_summary.csv',
 'bQuarterly':'02_B_INDUSTRY/core/quarterly_trade_margin.csv',
 'segmentQuarterly':'02_B_INDUSTRY/core/segment_margin_quarterly.csv',
 'peerMedians':'05_ABC_BC_CROSS/analysis_results/peer_medians_by_year.csv',
 'peerPanel':'01_A_COMPANY/core/financial_panel.csv',
 'peerCosts':'01_A_COMPANY/analysis_results/deep/A_PEER_COST_MARGIN_COMPARISON.csv',
 'hypotheses':'01_A_COMPANY/analysis_results/deep/HYPOTHESIS_EVIDENCE_MATRIX.csv',
 'evidence':'01_A_COMPANY/analysis_results/deep/A_B_C_EVIDENCE_REVIEW.csv',
}
TEXT_FIELDS={'item','id','company_id','company','year_month','quarter','period','partner_country','partner_country_name','top3_countries','segment','basis','source_filing_date','prev_source_report','source_page','source_report','statement_source_id','filed','edition'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def value(k,v):
 if v in ('','NA','NaN'):return None
 if k in TEXT_FIELDS:return v
 if v in ('true','false','True','False'):return v.lower()=='true'
 if re.fullmatch(r'-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?',v):return float(v) if any(c in v for c in '.eE') else int(v)
 return v
def unit(k,dataset):
 if k in ('pearson','spearman'):return 'correlation'
 if k.endswith('_p') or '_p_holm' in k:return 'p_value'
 if k.startswith('dln_') or k=='c_mean_change4':return 'ln_change_plain'
 if k=='c_cape_suez_log_ratio':return 'log1p_count_difference'
 if k=='kcci_route':return 'text_classification'
 if k in ('c_mean_volatility8','c_mean_volatility8_avg'):return 'log_sd'
 if k.endswith('_pct') or k.endswith('_pct_avg') or k=='gross_margin_pct':return 'percent'
 if k.endswith(('_margin','_growth')) or k.startswith('a_gap_') or k in ('gpm','opm','sga_ratio','cogs_ratio','cfo_margin'):return 'fraction'
 if 'hhi' in k:return 'hhi_0_1'
 if 'share' in k:return 'fraction'
 if k.endswith('_ton') or k=='weight_ton':return 'tonne'
 if 'krw_thousand' in k:return 'KRW_thousand'
 if k in ('revenue','cogs','gp','op','cfo'):return 'KRW'
 if 'mean7' in k:return 'vessels_per_day'
 if 'kcci' in k.lower() and 'qoq' not in k:return 'index_points'
 if k in ('n','n_months','months','c_weeks','lag_quarters','year'):return 'count'
 return 'source_defined'
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--team-data',type=Path,required=True);args=p.parse_args();base=args.team_data.resolve()
 sources=[];datasets={};fields={};out=R/'data/story/source';out.mkdir(parents=True,exist_ok=True)
 catalog=read(base/'00_START_HERE/DATASET_CATALOG.csv');catalog={x['file'].replace('\\','/'):x for x in catalog}
 dictionary=read(base/'00_START_HERE/FIELD_DICTIONARY.csv')
 for key,rel in FILES.items():
  src=base/rel;rows=read(src);entry=catalog.get(rel);assert rows and entry,f'Missing catalog/source {key}'
  h=sha(src);assert h==entry['sha256'],f'Input version mismatch {key}'
  dst=out/src.name
  if dst.exists():assert sha(dst)==h,f'Refuse to overwrite another source {key}'
  else:shutil.copyfile(src,dst)
  columns=[k for k in rows[0] if k!='tw_sales_region']
  datasets[key]=[{k:value(k,row[k]) for k in columns} for row in rows]
  defs={x['field']:x for x in dictionary if x['dataset_id']==entry['dataset_id']}
  fields[key]=[{'field':k,'sourceUnit':defs.get(k,{}).get('unit','source_defined'),'displayUnit':unit(k,key),'definition':defs.get(k,{}).get('definition','原 source column; see team dictionary'),'formula':defs.get(k,{}).get('formula_or_reference','SOURCE_VALUE'),'missing':'blank/NA → null; never zero'} for k in columns]
  sources.append({'dataset':key,'datasetId':entry['dataset_id'],'relativePath':rel,'sha256':h,'rows':len(rows),'columns':len(rows[0]),'projectedColumns':len(columns),'status':'LOCAL_CATALOG_SHA_MATCH; existing QA reused only in scope','originalPath':str(src)})
 b=datasets['bSummary'];datasets['bCorrelations']=[x for x in b if str(x['section']).startswith('마진과의_상관')];assert len(datasets['bCorrelations'])==4
 fields['bCorrelations']=fields['bSummary']
 assert [x['quarter'] for x in datasets['quarterly']]==[f'{y}Q{q}' for y in range(2023,2027) for q in range(1,5) if (y,q)<=(2026,3)]
 assert len(datasets['annual'])==6 and len(datasets['monthly'])==46 and len(datasets['countrySet'])==32
 assert set(x['partner_country'] for x in datasets['countrySet'])==set(x['partner_country'] for x in datasets['countryMap'] if x['kcci_route'] in ('지중해','북유럽'))
 public_sources=[{k:v for k,v in s.items() if k!='originalPath'} for s in sources]
 payload={'schemaVersion':'c-cross-review/1.0','approval':'TEAM_REVIEW_ONLY','researchStatus':'CONDITIONAL_REVIEW','datasets':datasets,'fields':fields,'sources':public_sources,'limitations':['Korean industry exports are not Taewoong cargo.','Business-table GP differs from separate-company GP and consolidated operating margin.','32-country set is author kcci_route classification, not actual Suez transit.','tw_sales_region is not used or projected.','2026-10 customs revision/provisional status not re-queried.','Annual peer level medians differ from median of company changes.','No causal effect or approved common route/owner.']}
 target=R/'public/data/cross-analysis.json';target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(payload,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n',encoding='utf8')
 (R/'data/story/IMPORT_MANIFEST.json').write_text(json.dumps({'schemaVersion':payload['schemaVersion'],'snapshot_sha256':sha(target),'sources':sources,'catalog_sha256':sha(base/'00_START_HERE/DATASET_CATALOG.csv'),'dictionary_sha256':sha(base/'00_START_HERE/FIELD_DICTIONARY.csv')},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print(json.dumps({'datasets':len(datasets),'sourceFiles':len(sources),'snapshot_sha256':sha(target),'quarterly':15,'annual':6,'monthly':46,'B_correlations':4,'countries':32},ensure_ascii=False))
if __name__=='__main__':main()
