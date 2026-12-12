from pathlib import Path
import csv,json,hashlib,math
import numpy as np
import pandas as pd
from analysis.c_external.runner.runtime import area_root
ROOT=area_root("regime")
OUT=ROOT/"inputs"
INP=OUT
MAX_AGE=14
import xlrd
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def clean(o):
    if isinstance(o,dict): return {str(k):clean(v) for k,v in o.items()}
    if isinstance(o,(list,tuple)): return [clean(v) for v in o]
    if isinstance(o,np.ndarray): return clean(o.tolist())
    if isinstance(o,np.generic): return clean(o.item())
    if isinstance(o,float) and not math.isfinite(o): return None
    if isinstance(o,(pd.Timestamp,Path)): return str(o)
    if o is pd.NA: return None
    return o


def dump(name,o):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(clean(o),sort_keys=True,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')


def save(name,f):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    f.to_csv(p,index=False,encoding='utf-8-sig',float_format='%.12g',na_rep='NA',lineterminator='\n')


def parse_raw():
    rows=[];manifest=[];sheet_records=[]
    for p in sorted((OUT/'raw').glob('*.xls')):
        digest=sha(p);book=xlrd.open_workbook(str(p))
        assert p.read_bytes()[:8]==bytes.fromhex('D0CF11E0A1B11AE1')
        for s in book.sheets():
            header=s.row_values(0)
            assert header[:3]==['구분','운임지수','등록일'] and s.ncols==4
            sheet_records.append(dict(file=p.name,sheet=s.name,nrows=s.nrows,ncols=s.ncols,header=header,source_order='descending',empty_fourth_column=all(s.cell_value(i,3)=='' for i in range(1,s.nrows))))
            for r in range(1,s.nrows):
                raw=s.row_values(r);kind=str(raw[0]).strip();value=float(str(raw[1]).replace(',','').strip())
                assert kind in ['SCFI','CCFI'] and value>0
                date=pd.Timestamp(str(raw[2]).strip())
                rows.append(dict(series=kind,observed_date=date,provider_registration_date=date,index_points=value,
                  source_file=p.name,source_sha256=digest,sheet=s.name,excel_row=r+1,series_cell=f'A{r+1}',value_cell=f'B{r+1}',date_cell=f'C{r+1}',
                  raw_series=raw[0],raw_value=raw[1],raw_registration_date=raw[2],original_unit_header=header[3],unit_header_cell='D1',economic_unit='index points',actual_verified=False))
        manifest.append(dict(file=p.name,bytes=p.stat().st_size,sha256=digest,format='OLE/BIFF XLS',origin='user KakaoTalk supplied attachment; original download clock unavailable',provider_url='https://nlic.go.kr/nlic/transInPortCt.action',local_inspection_date='2026-11-23',provenance_recorded_at='2026-11-22T15:10:30Z',provider_download_time=None))
    f=pd.DataFrame(rows).sort_values(['series','observed_date']).reset_index(drop=True)
    assert len(f)==790 and f.series.value_counts().to_dict()=={'CCFI':395,'SCFI':395}
    assert f.duplicated(['series','observed_date']).sum()==0
    assert f[f.series.eq('SCFI')].observed_date.tolist()==f[f.series.eq('CCFI')].observed_date.tolist()
    dump('raw_manifest.json',manifest);dump('sheet_headers.json',sheet_records)
    save('cleaned_weekly_indices.csv',f)
    return f


def native_features(raw):
    allframes=[]
    for kind,g in raw.groupby('series',sort=True):
        g=g.sort_values('observed_date').copy().reset_index(drop=True)
        log=np.log(g.index_points)
        g['loglevel']=log;g['logchg1']=log.diff();g['logchg4']=log.diff(4)
        g['std8']=log.diff().rolling(8,min_periods=8).std(ddof=1)
        g['gap_days']=g.observed_date.diff().dt.days
        g['span_4obs_days']=(g.observed_date-g.observed_date.shift(4)).dt.days
        g['span_std8_days']=(g.observed_date-g.observed_date.shift(8)).dt.days
        g['feature_window_last_observed_date']=g.observed_date
        g['assumed_available_date']=g.observed_date+pd.Timedelta(days=1)
        g['quality_extreme_logchg1']=g.logchg1.abs().gt(.25)
        g['non_friday_registration']=g.observed_date.dt.dayofweek.ne(4)
        allframes.append(g)
    return pd.concat(allframes,ignore_index=True)


def align(native,base,extra_delay=0):
    result=base.sort_values('date').copy().reset_index(drop=True)
    result['date']=pd.to_datetime(result.date).astype('datetime64[ns]')
    for series in ['SCFI','CCFI']:
        g=native[native.series.eq(series)].copy().sort_values('observed_date')
        cols=['observed_date','assumed_available_date','index_points','loglevel','logchg1','logchg4','std8','span_4obs_days','span_std8_days','feature_window_last_observed_date','source_file','source_sha256','value_cell','date_cell']
        g=g[cols];g['assumed_available_date']+=pd.Timedelta(days=extra_delay)
        g['assumed_available_date']=pd.to_datetime(g.assumed_available_date).astype('datetime64[ns]')
        pre=series.lower()+'_';g=g.rename(columns={c:pre+c for c in g})
        result=pd.merge_asof(result,g,left_on='date',right_on=pre+'assumed_available_date',direction='backward',allow_exact_matches=True)
        result[pre+'age_days']=(result.date-result[pre+'observed_date']).dt.days
        result[pre+'stale_ge10']=result[pre+'age_days'].ge(10)
        result[pre+'age_exceeds14']=result[pre+'age_days'].gt(MAX_AGE)
        result[pre+'actual_verified']=False
        for c in ['index_points','loglevel','logchg1','logchg4','std8']:
            result.loc[result[pre+'age_exceeds14'],pre+c]=np.nan
    return result


def divergence(f,devmask):
    f=f.copy();pars={}
    for c in ['log_kcci','change_4_release','scfi_loglevel','scfi_logchg4','ccfi_loglevel','ccfi_logchg4','scfi_logchg1','ccfi_logchg1']:
        pars[c]=dict(mean=float(f.loc[devmask,c].mean()),std_ddof0=float(f.loc[devmask,c].std(ddof=0)))
        f['z_'+c]=(f[c]-pars[c]['mean'])/pars[c]['std_ddof0']
    for s in ['scfi','ccfi']:
        f['direction_gap_'+s]=f[s+'_logchg4']-f.change_4_release
        f['z_direction_gap_'+s]=f['z_'+s+'_logchg4']-f.z_change_4_release
        f['level_divergence_'+s]=f['z_'+s+'_loglevel']-f.z_log_kcci
        f['direction_disagrees_'+s]=(np.sign(f[s+'_logchg4'])!=np.sign(f.change_4_release)).where(f[[s+'_logchg4','change_4_release']].notna().all(axis=1))
    f['spot_contract_gap']=f.z_scfi_logchg1-f.z_ccfi_logchg1
    return f,pars
