"""Origin-only features and calendar-H28 targets. No fitting or model selection."""
from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd
from analysis.c_external.runner.runtime import area_root
ROOT=area_root("forecast")
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def savecsv(name,d):d.to_csv(ROOT/name,index=False,encoding='utf-8-sig',na_rep='NA',float_format='%.12g',lineterminator='\n')
def savejson(name,o):(ROOT/name).write_text(json.dumps(o,ensure_ascii=False,indent=2,default=str,allow_nan=False),encoding='utf-8')
FEATURES={'RIDGE':['eumed_r1','eumed_r4'],'RIDGE_SCFI':['eumed_r1','eumed_r4','scfi_r4'],'RIDGE_CCFI':['eumed_r1','eumed_r4','ccfi_r4'],'RIDGE_BOTH':['eumed_r1','eumed_r4','scfi_r4','ccfi_r4'],'RIDGE_FX':['eumed_r1','eumed_r4','fx_r4'],'RIDGE_BRENT':['eumed_r1','eumed_r4','brent_r4'],'RIDGE_FX_BRENT':['eumed_r1','eumed_r4','fx_r4','brent_r4']}
def build(delay=1):
    d=pd.read_csv(ROOT/'inputs/routes.csv',parse_dates=['date']).sort_values('date').reset_index(drop=True)
    d['EUMED']=(2*d.KNEI+d.KMDI)/3
    for series,key in [('EUMED','eumed'),('KCCI','kcci')]:
        for k in [1,4,8]:d[f'{key}_r{k}']=100*np.log(d[series]/d[series].shift(k))
    d['kcci_vol8']=np.log(d.KCCI/d.KCCI.shift(1)).rolling(8).std(ddof=1)
    d['gap_days']=d.date.diff().dt.days
    weekly=pd.read_csv(ROOT/'inputs/weekly_indices.csv',parse_dates=['observed_date','provider_registration_date'])
    for s in ['SCFI','CCFI']:
        w=weekly[weekly.series.eq(s)].sort_values('observed_date').copy();w['available']=w.provider_registration_date+pd.Timedelta(days=delay)
        w['r1']=100*np.log(w.index_points/w.index_points.shift(1));w['r4']=100*np.log(w.index_points/w.index_points.shift(4))
        w['window_start']=w.observed_date.shift(4)
        rows=[]
        for origin in d.date:
            p=w[w.available<=origin]
            if p.empty:rows.append({});continue
            a=p.iloc[-1];age=(origin-a.observed_date).days
            rows.append({s.lower()+'_value':a.index_points,s.lower()+'_r1':a.r1 if age<=14 else np.nan,s.lower()+'_r4':a.r4 if age<=14 else np.nan,s.lower()+'_source_date':a.observed_date,s.lower()+'_assumed_available':a.available,s.lower()+'_age_days':age,s.lower()+'_window_start':a.window_start})
        d=pd.concat([d,pd.DataFrame(rows)],axis=1)
    for s in ['fx','brent']:
        raw=pd.read_csv(ROOT/f'inputs/{s}_daily.csv',parse_dates=['date']);raw=raw[raw.value>0].sort_values('date')
        means=[];lastobs=[];ns=[];av=[]
        for origin in d.date:
            window_end=origin-pd.Timedelta(days=delay-1)
            r=raw[(raw.date>=window_end-pd.Timedelta(days=7))&(raw.date<window_end)&(raw.date+pd.Timedelta(days=delay)<=origin)]
            means.append(r.value.mean());lastobs.append(r.date.max());ns.append(len(r));av.append(r.date.max()+pd.Timedelta(days=delay) if len(r) else pd.NaT)
        d[s+'_mean7']=means;d[s+'_source_end']=lastobs;d[s+'_n_daily']=ns;d[s+'_assumed_available']=av
        d[s+'_window_end_exclusive']=d.date-pd.to_timedelta(delay-1,unit='D')
        d[s+'_r4']=100*np.log(d[s+'_mean7']/d[s+'_mean7'].shift(4))
    records=[]
    for i,r in d.iterrows():
        wanted=r.date+pd.Timedelta(days=28);c=d[(d.date>r.date)&((d.date-wanted).abs()<=pd.Timedelta(days=3))].copy()
        c['offset']=(c.date-wanted).abs();c=c.sort_values(['offset','date'])
        if len(c):
            j=int(c.index[0]);target=d.iloc[j];target_date=target.date;steps=j-i
        else:j=None;target_date=pd.NaT;steps=np.nan
        a={'origin':r.date,'nominal_target_date':wanted,'target_date':target_date,'horizon_days':(target_date-r.date).days if j is not None else np.nan,'target_release_steps':steps,'target_match':'MATCHED' if j is not None else 'NO_OBSERVED_MATCH','target_value_available':j is not None}
        for s in ['EUMED','KCCI']:
            a[s+'_origin']=r[s];a[s+'_future']=d.iloc[j][s] if j is not None else np.nan;a[s+'_y28']=100*np.log(d.iloc[j][s]/r[s]) if j is not None else np.nan
            a[s+'_next_y']=100*np.log(d.iloc[i+1][s]/r[s]) if i+1<len(d) else np.nan
        a['next_target_date']=d.iloc[i+1].date if i+1<len(d) else pd.NaT;records.append(a)
    target=pd.DataFrame(records)
    d=pd.concat([d,target.drop(columns='origin')],axis=1)
    look=json.loads((ROOT/'inputs/v4_information_lookup.json').read_text(encoding='utf-8'))
    for field in ['level_state','direction_state','volatility_state','partial_freight_joint_state']:
        d['v4_'+field]=[look.get(str(x.date()),{}).get('state',{}).get(field) for x in d.date]
    d['v4_calibration_n']=[look.get(str(x.date()),{}).get('calibration_n') for x in d.date]
    d['v4_state_basis']=[look.get(str(x.date()),{}).get('state_basis') for x in d.date]
    allfeatures=sorted(set(sum(FEATURES.values(),[])))
    d['features_complete']=d[allfeatures].notna().all(axis=1)
    d['retrospective_snapshot_not_verified_vintage']=True
    return d
def main():
    d=build();lag=build(8);savecsv('inputs/forecast_features.csv',d);savecsv('inputs/forecast_features_lag8.csv',lag)
    summary={'rows':len(d),'period':[str(d.date.min().date()),str(d.date.max().date())],'h28_pairs':int(d.target_value_available.sum()),'match_horizon_counts':d.horizon_days.value_counts().sort_index().to_dict(),'target_steps_counts':d.target_release_steps.value_counts().sort_index().to_dict(),'features_complete':int(d.features_complete.sum()),'legacy68_original_rows_found':False,'actual_verified':False}
    savejson('audit/data_build_summary.json',summary);print(json.dumps(summary,default=str))
if __name__=='__main__':main()
