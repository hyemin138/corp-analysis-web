"""
C 운임 예측용 특징·정답 생성 (모델 학습·선택 없음)
- 실행: 저장소 루트에서 python -m analysis.c_external.runner.run c-features
- 입력: _local/work/forecast/inputs/ (routes.csv, weekly_indices.csv, fx_daily.csv, brent_daily.csv,
        v4_information_lookup.json)
- 결과: forecast/inputs/forecast_features.csv(가용일 +1일), forecast_features_lag8.csv(+8일 민감도),
        forecast/audit/data_build_summary.json
- 주의: 예측 시점(origin)에 알 수 있던 값만 특징으로 사용, 정답은 달력 28일 뒤 100×로그변화
"""
from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd
from analysis.c_external.runner.runtime import area_root
ROOT=area_root("forecast")


def sha(p):
    """파일의 SHA-256 해시"""
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def savecsv(name,d):
    """표의 CSV 저장 (결측은 'NA', 줄바꿈은 LF)"""
    d.to_csv(ROOT/name,index=False,encoding='utf-8-sig',na_rep='NA',float_format='%.12g',lineterminator='\n')


def savejson(name,o):
    """객체의 JSON 저장"""
    (ROOT/name).write_text(json.dumps(o,ensure_ascii=False,indent=2,default=str,allow_nan=False),encoding='utf-8')


# ============================ [설정] ============================
# Ridge 계열 모델별 특징 (EUMED 1·4주 변화 + 외부 지표)
FEATURES={'RIDGE':['eumed_r1','eumed_r4'],
          'RIDGE_SCFI':['eumed_r1','eumed_r4','scfi_r4'],
          'RIDGE_CCFI':['eumed_r1','eumed_r4','ccfi_r4'],
          'RIDGE_BOTH':['eumed_r1','eumed_r4','scfi_r4','ccfi_r4'],
          'RIDGE_FX':['eumed_r1','eumed_r4','fx_r4'],
          'RIDGE_BRENT':['eumed_r1','eumed_r4','brent_r4'],
          'RIDGE_FX_BRENT':['eumed_r1','eumed_r4','fx_r4','brent_r4']}
# ===============================================================


def build(delay=1):
    """예측 시점별 특징과 28일 뒤 정답 표 (delay = 외부 지표 발표 후 가용까지의 가정 일수)"""
    # 1. 노선 운임으로 EUMED 계산과 운임 변화율
    d=pd.read_csv(ROOT/'inputs/routes.csv',parse_dates=['date']).sort_values('date').reset_index(drop=True)
    d['EUMED']=(2*d.KNEI+d.KMDI)/3
    for series,key in [('EUMED','eumed'),('KCCI','kcci')]:
        for k in [1,4,8]:d[f'{key}_r{k}']=100*np.log(d[series]/d[series].shift(k))
    d['kcci_vol8']=np.log(d.KCCI/d.KCCI.shift(1)).rolling(8).std(ddof=1)
    d['gap_days']=d.date.diff().dt.days

    # 2. SCFI·CCFI: 예측 시점에 가용한 최신 주간 지수 연결 (14일 초과 경과 시 변화율 결측)
    weekly=pd.read_csv(ROOT/'inputs/weekly_indices.csv',parse_dates=['observed_date','provider_registration_date'])
    for s in ['SCFI','CCFI']:
        w=weekly[weekly.series.eq(s)].sort_values('observed_date').copy()
        w['available']=w.provider_registration_date+pd.Timedelta(days=delay)
        w['r1']=100*np.log(w.index_points/w.index_points.shift(1))
        w['r4']=100*np.log(w.index_points/w.index_points.shift(4))
        w['window_start']=w.observed_date.shift(4)
        rows=[]
        for origin in d.date:
            p=w[w.available<=origin]
            if p.empty:
                rows.append({})
                continue
            a=p.iloc[-1]
            age=(origin-a.observed_date).days
            rows.append({s.lower()+'_value':a.index_points,s.lower()+'_r1':a.r1 if age<=14 else np.nan,
                         s.lower()+'_r4':a.r4 if age<=14 else np.nan,s.lower()+'_source_date':a.observed_date,
                         s.lower()+'_assumed_available':a.available,s.lower()+'_age_days':age,
                         s.lower()+'_window_start':a.window_start})
        d=pd.concat([d,pd.DataFrame(rows)],axis=1)

    # 3. 환율·Brent: 예측 시점 직전 7일 일별 평균과 4주 변화율
    for s in ['fx','brent']:
        raw=pd.read_csv(ROOT/f'inputs/{s}_daily.csv',parse_dates=['date'])
        raw=raw[raw.value>0].sort_values('date')
        means=[]
        lastobs=[]
        ns=[]
        av=[]
        for origin in d.date:
            window_end=origin-pd.Timedelta(days=delay-1)
            r=raw[(raw.date>=window_end-pd.Timedelta(days=7))&(raw.date<window_end)&(raw.date+pd.Timedelta(days=delay)<=origin)]
            means.append(r.value.mean())
            lastobs.append(r.date.max())
            ns.append(len(r))
            av.append(r.date.max()+pd.Timedelta(days=delay) if len(r) else pd.NaT)
        d[s+'_mean7']=means
        d[s+'_source_end']=lastobs
        d[s+'_n_daily']=ns
        d[s+'_assumed_available']=av
        d[s+'_window_end_exclusive']=d.date-pd.to_timedelta(delay-1,unit='D')
        d[s+'_r4']=100*np.log(d[s+'_mean7']/d[s+'_mean7'].shift(4))

    # 4. 정답: 28일 뒤(±3일)에 가장 가까운 실제 발표일 값과의 로그변화, 다음 발표 변화
    records=[]
    for i,r in d.iterrows():
        wanted=r.date+pd.Timedelta(days=28)
        c=d[(d.date>r.date)&((d.date-wanted).abs()<=pd.Timedelta(days=3))].copy()
        c['offset']=(c.date-wanted).abs()
        c=c.sort_values(['offset','date'])
        if len(c):
            j=int(c.index[0])
            target=d.iloc[j]
            target_date=target.date
            steps=j-i
        else:
            j=None
            target_date=pd.NaT
            steps=np.nan
        a={'origin':r.date,'nominal_target_date':wanted,'target_date':target_date,
           'horizon_days':(target_date-r.date).days if j is not None else np.nan,'target_release_steps':steps,
           'target_match':'MATCHED' if j is not None else 'NO_OBSERVED_MATCH','target_value_available':j is not None}
        for s in ['EUMED','KCCI']:
            a[s+'_origin']=r[s]
            a[s+'_future']=d.iloc[j][s] if j is not None else np.nan
            a[s+'_y28']=100*np.log(d.iloc[j][s]/r[s]) if j is not None else np.nan
            a[s+'_next_y']=100*np.log(d.iloc[i+1][s]/r[s]) if i+1<len(d) else np.nan
        a['next_target_date']=d.iloc[i+1].date if i+1<len(d) else pd.NaT
        records.append(a)
    target=pd.DataFrame(records)
    d=pd.concat([d,target.drop(columns='origin')],axis=1)

    # 5. 시장상태(v4) 정보 연결 (예측 변수로는 쓰지 않음)과 특징 완비 여부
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
    """기본(+1일)·민감도(+8일) 특징표 저장과 요약 기록"""
    d=build()
    lag=build(8)
    savecsv('inputs/forecast_features.csv',d)
    savecsv('inputs/forecast_features_lag8.csv',lag)
    summary={'rows':len(d),'period':[str(d.date.min().date()),str(d.date.max().date())],
             'h28_pairs':int(d.target_value_available.sum()),
             'match_horizon_counts':d.horizon_days.value_counts().sort_index().to_dict(),
             'target_steps_counts':d.target_release_steps.value_counts().sort_index().to_dict(),
             'features_complete':int(d.features_complete.sum()),'legacy68_original_rows_found':False,'actual_verified':False}
    savejson('audit/data_build_summary.json',summary)
    print(json.dumps(summary,default=str))


if __name__=='__main__':main()
