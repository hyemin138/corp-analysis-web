from pathlib import Path
import csv,json,hashlib,math
import numpy as np
import pandas as pd
from analysis.c_external.runner.runtime import area_root
ROOT=area_root("regime")
OUT=ROOT/"inputs"
INP=OUT
MAX_AGE=14
def native_features(frame):
    """Actual observation differences and backward-only calendar matching."""
    results=[]
    for series,g in frame.groupby('series',sort=True):
        g=g.sort_values('date').reset_index(drop=True).copy()
        assert not g.date.duplicated().any() and (g.value>0).all()
        g['loglevel']=np.log(g.value); g['gap_days']=g.date.diff().dt.days
        for k in [1,4,12]:
            g[f'log_obs{k}']=np.log(g.value/g.value.shift(k))
            g[f'pct_obs{k}']=100*(g.value/g.value.shift(k)-1)
            g[f'elapsed_obs{k}']=(g.date-g.date.shift(k)).dt.days
            g[f'start_obs{k}']=g.date.shift(k)
        g['vol8']=g.log_obs1.rolling(8,min_periods=8).std(ddof=1)
        for days in [28,84]:
            js=np.searchsorted(g.date.to_numpy(),(g.date-pd.Timedelta(days=days)).to_numpy(),side='right')-1
            starts=[]; vals=[]; ages=[]; gaps=[]
            for i,j in enumerate(js):
                starts.append(g.date.iloc[j] if j>=0 else pd.NaT)
                vals.append(g.value.iloc[j] if j>=0 else np.nan)
                ages.append((g.date.iloc[i]-pd.Timedelta(days=days)-g.date.iloc[j]).days if j>=0 else np.nan)
                gaps.append(g.gap_days.iloc[j+1:i+1].max() if j>=0 else np.nan)
            g[f'start_cal{days}']=starts; g[f'base_cal{days}']=vals
            g[f'target_age_cal{days}']=ages; g[f'maxgap_cal{days}']=gaps
            g[f'elapsed_cal{days}']=(g.date-g[f'start_cal{days}']).dt.days
            for cap in [14,7]:
                ok=g[f'target_age_cal{days}']<=cap
                g[f'log_cal{days}_age{cap}']=np.log(g.value/g[f'base_cal{days}']).where(ok)
                g[f'pct_cal{days}_age{cap}']=(100*(g.value/g[f'base_cal{days}']-1)).where(ok)
        results.append(g)
    return pd.concat(results,ignore_index=True)


def asof_series(native,dates,series,lag=0):
    g=native[native.series==series].copy().sort_values('date')
    g['available_date']=g.date+pd.Timedelta(days=1+lag)
    r=pd.merge_asof(pd.DataFrame({'date':dates}).sort_values('date'),g.rename(columns={'date':'source_date'}),left_on='date',right_on='available_date',direction='backward')
    r['source_age_days']=(r.date-r.source_date).dt.days
    for c in [c for c in r if c.startswith(('log_','pct_','vol8'))]: r.loc[r.source_age_days>14,c]=np.nan
    r['actual_verified']=False
    return r
