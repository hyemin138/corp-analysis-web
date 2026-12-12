"""
C 지수 공통 특징: 실제 관측 간 차분과 과거 방향 달력 창(28·84일) 특징
- 실행: pipeline.py가 불러 사용 (c-preprocess 단계)
- 입력: KCCI·SCFI·CCFI 지수 시계열 (date, value, series 열)
- 결과: native_time_series.csv (pipeline.py에서 저장)
- 주의: 달력 창은 과거 관측만 사용(미래 값 미사용), 기준 시점과 14일·7일 넘게 떨어진 값은 결측 처리
"""
from pathlib import Path
import csv,json,hashlib,math
import numpy as np
import pandas as pd
from analysis.c_external.runner.runtime import area_root

# ============================ [설정] ============================
# 세 전처리 파일에 같은 블록이 있음 (INP는 미사용)
ROOT=area_root("regime")
OUT=ROOT/"inputs"
INP=OUT
MAX_AGE=14
# ===============================================================


def native_features(frame):
    """모든 지수 공통 관측 차분·달력 창 특징 (weekly.py의 같은 이름 함수와 다름)"""
    results=[]
    for series,g in frame.groupby('series',sort=True):
        # 1. 지수별 정렬과 1·4·12개 관측 전 대비 변화
        g=g.sort_values('date').reset_index(drop=True).copy()
        assert not g.date.duplicated().any() and (g.value>0).all()
        g['loglevel']=np.log(g.value)
        g['gap_days']=g.date.diff().dt.days
        for k in [1,4,12]:
            g[f'log_obs{k}']=np.log(g.value/g.value.shift(k))
            g[f'pct_obs{k}']=100*(g.value/g.value.shift(k)-1)
            g[f'elapsed_obs{k}']=(g.date-g.date.shift(k)).dt.days
            g[f'start_obs{k}']=g.date.shift(k)
        g['vol8']=g.log_obs1.rolling(8,min_periods=8).std(ddof=1)

        # 2. 28·84일 전 시점 이전의 가장 가까운 관측을 기준으로 한 달력 창 변화
        for days in [28,84]:
            js=np.searchsorted(g.date.to_numpy(),(g.date-pd.Timedelta(days=days)).to_numpy(),side='right')-1
            starts=[]
            vals=[]
            ages=[]
            gaps=[]
            for i,j in enumerate(js):
                starts.append(g.date.iloc[j] if j>=0 else pd.NaT)
                vals.append(g.value.iloc[j] if j>=0 else np.nan)
                ages.append((g.date.iloc[i]-pd.Timedelta(days=days)-g.date.iloc[j]).days if j>=0 else np.nan)
                gaps.append(g.gap_days.iloc[j+1:i+1].max() if j>=0 else np.nan)
            g[f'start_cal{days}']=starts
            g[f'base_cal{days}']=vals
            g[f'target_age_cal{days}']=ages
            g[f'maxgap_cal{days}']=gaps
            g[f'elapsed_cal{days}']=(g.date-g[f'start_cal{days}']).dt.days

            # 3. 기준 관측이 목표 시점과 14일·7일 이내일 때만 변화율 사용
            for cap in [14,7]:
                ok=g[f'target_age_cal{days}']<=cap
                g[f'log_cal{days}_age{cap}']=np.log(g.value/g[f'base_cal{days}']).where(ok)
                g[f'pct_cal{days}_age{cap}']=(100*(g.value/g[f'base_cal{days}']-1)).where(ok)
        results.append(g)
    return pd.concat(results,ignore_index=True)


def asof_series(native,dates,series,lag=0):
    """기준 날짜마다 가용일(관측일+1+lag일) 이전의 최신 지수 값 연결 (원 코드 이식 함수, 현재 파이프라인에서는 미사용)"""
    g=native[native.series==series].copy().sort_values('date')
    g['available_date']=g.date+pd.Timedelta(days=1+lag)
    r=pd.merge_asof(pd.DataFrame({'date':dates}).sort_values('date'),g.rename(columns={'date':'source_date'}),
                    left_on='date',right_on='available_date',direction='backward')
    r['source_age_days']=(r.date-r.source_date).dt.days
    for c in [c for c in r if c.startswith(('log_','pct_','vol8'))]: r.loc[r.source_age_days>14,c]=np.nan
    r['actual_verified']=False
    return r
