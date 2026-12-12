"""
C 시장상태 분석: 운임 3축 상태 라벨·연속 구간·전환·통항 비교 (설명용, 예측 아님)
- 실행: 저장소 루트에서 python -m analysis.c_external.runner.run c-regime
- 입력: _local/work/regime/inputs/ (joined_features.csv, native_time_series.csv, portwatch_canonical.csv,
        weekly_indices.csv, selected_cases.csv)
- 결과: _local/work/regime/analysis/ (상태·구간·전환·민감도 CSV·JSON), regime/dashboard/
- 주의: 개발기간(2023~2025) 고정 임계값에 의한 사후 분류이며 위험등급·인과 근거 아님
"""
import json, hashlib, shutil, tempfile
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
import pandas as pd

# ============================ [설정] ============================
AXES=['KCCI','change_4_release','volatility_8_release']          # 상태 분류 3축 (수준·방향·변동성)
ROUTES=['suez','bab','cape','panama']                            # 통항 비교 항로
FEATURES=AXES+['europe_relative','route_dispersion','scfi_logchg1','ccfi_std8']
# ===============================================================


def clean(v):
    """JSON 저장이 가능한 기본 자료형으로의 변환 (NaN·무한대는 None)"""
    if isinstance(v,dict):return {str(k):clean(x) for k,x in v.items()}
    if isinstance(v,(list,tuple)):return [clean(x) for x in v]
    if isinstance(v,(np.integer,)):return int(v)
    if isinstance(v,(np.floating,float)):return None if not np.isfinite(v) else float(v)
    if isinstance(v,(np.bool_,)):return bool(v)
    if isinstance(v,(pd.Timestamp,)):return v.isoformat()[:10]
    if v is pd.NA or v is pd.NaT:return None
    return v


def dump(path,obj):
    """객체의 JSON 파일 저장"""
    path.write_text(json.dumps(clean(obj),ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')


def save(root,name,df):
    """표의 CSV·JSON 동시 저장 (dict 열은 CSV에서 JSON 문자열로 기록)"""
    csvdf=df.copy()
    for col in csvdf:
        if csvdf[col].map(lambda x:isinstance(x,dict)).any():
            csvdf[col]=csvdf[col].map(lambda x:json.dumps(clean(x),ensure_ascii=False,sort_keys=True) if isinstance(x,dict) else x)
    csvdf.to_csv(root/'analysis'/f'{name}.csv',index=False,encoding='utf-8-sig',na_rep='NA',float_format='%.12g')
    dump(root/'analysis'/f'{name}.json',{'schema':'c-regime-v4.1','rows':df.to_dict('records')})


def fit(d,q=(1/3,2/3),b=1/3):
    """개발기간 자료로 정한 3축 임계값 (소수 9자리 반올림)"""
    return {k:[round(float(x),9) for x in v] for k,v in fit_raw(d,q,b).items()}


def fit_raw(d,q=(1/3,2/3),b=1/3):
    """반올림 전 3축 임계값: 수준·변동성은 분위수, 방향은 절댓값 분위수의 ± 구간"""
    return {'KCCI':d.KCCI.quantile(list(q)).tolist(),
            'volatility_8_release':d.volatility_8_release.quantile(list(q)).tolist(),
            'change_4_release':[-d.change_4_release.abs().quantile(b),d.change_4_release.abs().quantile(b)]}


def label(d,t):
    """임계값에 따른 3축 상태 라벨 (경계값은 가운데 상태, 결측은 'NA')"""
    z=pd.DataFrame(index=d.index)
    for f,col,names in zip(AXES,
                           ['level_state','direction_state','volatility_state'],
                           [['low','middle','high'],['falling','sideways','rising'],['low','middle','high']]):
        x=d[f].round(9)
        lo,hi=[round(v,9) for v in t[f]]
        z[col]=np.select([x<lo,x>hi,x.notna()],[names[0],names[2],names[1]],default='NA')
    return z


def continuity(d,state='representative_regime',gap=10):
    """같은 상태가 이어진 구간(run)과 상태 전환 목록 (관측 간격이 gap일 초과면 끊김)"""
    # 1. 유효 관측과 연결 여부
    valid=d.primary_eligible & d[state].notna() & d[state].ne('NA')
    days=d.date.diff().dt.days
    connected=valid & valid.shift(fill_value=False) & days.le(gap)
    segment=(~connected).cumsum()

    # 2. 구간 시작 표시와 구간별 요약
    starts=~connected | d[state].ne(d[state].shift())
    runid=starts.cumsum()
    runs=[]
    for rid,g in d[valid].groupby(runid[valid]):
        first,last=g.index[0],g.index[-1]
        reason='start' if first==0 else 'invalid' if not valid.iloc[first-1] else 'gap' if days.iloc[first]>gap else 'state_change'
        runs.append({'run_id':int(rid),'state':g[state].iloc[0],'start':g.date.iloc[0],'end':g.date.iloc[-1],
                     'observed_n':len(g),'calendar_span_days':(g.date.iloc[-1]-g.date.iloc[0]).days,
                     'interval_coverage':1.0 if len(g)>1 else np.nan,'break_reason':reason,
                     'split_start':g.split.iloc[0],'split_end':g.split.iloc[-1],'short_le2':len(g)<=2})

    # 3. 연결된 관측 사이의 상태 전환
    mask=connected & d[state].ne(d[state].shift())
    trans=pd.DataFrame([{'index':int(i),'before_date':d.date.iloc[i-1],'date':d.date.iloc[i],
                         'from_state':d[state].iloc[i-1],'to_state':d[state].iloc[i],'gap_days':days.iloc[i],
                         'split':d.split.iloc[i],'split_boundary':d.split.iloc[i]!=d.split.iloc[i-1],
                         'segment':int(segment.iloc[i])} for i in d.index[mask]])
    result=pd.DataFrame(runs)
    if len(result):result['start_reason']=result.break_reason
    return result,trans,segment,connected


def analyze(root):
    """시장상태 분석 전체 실행 (상태 라벨 → 통항 → 구간·전환 → 민감도 → 검증 → 대시보드 요약)"""
    # 1. 입력과 개발기간(2023~2025 공통표본) 지정
    (root/'analysis').mkdir(exist_ok=True)
    d=pd.read_csv(root/'inputs/joined_features.csv',parse_dates=['date']).sort_values('date').reset_index(drop=True)
    dev=d.common_sample & d.date.dt.year.between(2023,2025)

    # 2. 운임 3축 상태 라벨과 대표 상태(수준|방향)
    t=fit(d[dev])
    labs=label(d,t)
    for c in labs:d[c]=labs[c]
    d['primary_eligible']=d.common_sample
    d['partial_freight_state']=labs.agg('|'.join,axis=1)
    d['partial_freight_joint_state']=d.partial_freight_state.where(labs.ne('NA').all(axis=1))
    d['partial_freight_axes']=[{k:(None if v=='NA' else v) for k,v in row.items()} for row in labs.to_dict('records')]
    d['representative_regime']=(d.level_state+'|'+d.direction_state).where(d.primary_eligible)
    d['joint_state']=d.partial_freight_state.where(d.primary_eligible)

    # 3. 관측 간격·창 길이 점검 항목
    d['gap_days']=d.date.diff().dt.days
    d['gap_break']=d.gap_days.gt(10)
    d['common']=d.common_sample
    d['actual_verified']=False
    d['classification_basis']='retrospective_fixed_2023_2025_common151'
    d['state_basis']='retrospective_fixed_dev'
    d['direction_window_days']=(d.date-d.date.shift(4)).dt.days
    d['vol_window_days']=(d.date-d.date.shift(8)).dt.days
    d['direction_window_max_gap']=d.gap_days.rolling(4).max()
    d['vol_window_max_gap']=d.gap_days.rolling(8).max()
    d['window_contains_gap']=d.direction_window_max_gap.gt(10)|d.vol_window_max_gap.gt(10)
    pool=np.sort(d.loc[dev,'KCCI'])
    d['KCCI_development_percentile']=d.KCCI.map(lambda x:np.searchsorted(pool,x,side='right')/len(pool))
    native=pd.read_csv(root/'inputs/native_time_series.csv',parse_dates=['date'])
    kn=native[native.series.eq('KCCI')].set_index('date')
    d['direction_cal28']=d.date.map(kn.log_cal28_age14)

    # 4. 항로별 통항 특징과 수동 재계산 검증
    # 일별 창은 KCCI 발표 전날까지로, 기존 7일 통항 패널과 같은 기준
    pw=pd.read_csv(root/'inputs/portwatch_canonical.csv',parse_dates=['date'])
    route_names={'suez':'Suez','bab':'Bab','cape':'Cape','panama':'Panama'}
    flowthreshold={}
    checks=[]
    for r in ROUTES:
        # 4-1. 7일 평균·28일 전 대비·84일 추세
        g=pw[pw.portname.str.contains(route_names[r],case=False)].set_index('date').sort_index()
        if g.index.has_duplicates:raise ValueError('duplicate daily route '+r)
        s=g.n_container.reindex(pd.date_range(g.index.min(),g.index.max(),freq='D'))
        mean=s.rolling(7,min_periods=7).mean()
        trend=s.rolling(84,min_periods=84).mean()
        dates=d.date-pd.Timedelta(days=1)
        v=mean.reindex(dates).to_numpy()
        base=mean.reindex(dates-pd.Timedelta(days=28)).to_numpy()
        d[r+'_mean7']=v
        d[r+'_base28']=base
        d[r+'_pct28']=np.divide(v-base,base,out=np.full(len(d),np.nan),where=base!=0)*100
        d[r+'_log1p28']=np.log1p(v)-np.log1p(base)
        d[r+'_trend84']=trend.reindex(dates).to_numpy()
        d[r+'_deviation84']=v-d[r+'_trend84']
        d[r+'_actual_zero']=d[r+'_mean7'].eq(0)
        d[r+'_missing']=d[r+'_mean7'].isna()

        # 4-2. 개발기간 기준 통항 수준 상태와 급변 표시
        low,high=d.loc[dev,r+'_mean7'].quantile([1/3,2/3])
        q90=d.loc[dev,r+'_log1p28'].abs().quantile(.9)
        flowthreshold[r]={'low':low,'high':high,'abs_log1p28_q90':q90}
        d[r+'_state']=np.select([d[r+'_mean7']<low,d[r+'_mean7']>high,d[r+'_mean7'].notna()],['low','high','middle'],default='NA')
        if r=='panama':d.drop(columns=[r+'_state'],inplace=True)
        pool=np.sort(d.loc[dev,r+'_mean7'].dropna())
        d[r+'_development_percentile']=d[r+'_mean7'].map(lambda x:np.searchsorted(pool,x,side='right')/len(pool) if pd.notna(x) else np.nan)
        d[r+'_rapid_q90']=d[r+'_log1p28'].abs().gt(q90)

        # 4-3. 기존 값·수동 창 계산과의 차이
        checks.append({'check':r+'_mean7_native','max_abs_error':float((d[r+'_mean7']-d[r+'_mean']).abs().max())})
        independent=[]
        for i in [20,85,150,190]:
            end=d.date.iloc[i]-pd.Timedelta(days=1)
            now=s.loc[end-pd.Timedelta(days=6):end]
            old=s.loc[end-pd.Timedelta(days=34):end-pd.Timedelta(days=28)]
            wide=s.loc[end-pd.Timedelta(days=83):end]
            if len(now)==7 and len(old)==7 and len(wide)==84 and now.notna().all() and old.notna().all() and wide.notna().all():
                a=sum(now.tolist())/7
                b=sum(old.tolist())/7
                c=sum(wide.tolist())/84
                independent.extend([abs((np.log1p(a)-np.log1p(b))-d.loc[i,r+'_log1p28']),abs(c-d.loc[i,r+'_trend84'])])
        checks.append({'check':r+'_28_84_manual_windows','max_abs_error':max(independent)})

    def flow(q):
        """수에즈·바브엘만데브 대 희망봉 통항의 상대 상황 분류 (q 분위수 기준)"""
        lo={r:d.loc[dev,r+'_mean7'].quantile(q) for r in ROUTES}
        hi={r:d.loc[dev,r+'_mean7'].quantile(1-q) for r in ROUTES}
        a=(d.suez_mean7<lo['suez'])&(d.bab_mean7<lo['bab'])&(d.cape_mean7>hi['cape'])
        b=(d.suez_mean7>hi['suez'])&(d.bab_mean7>hi['bab'])&(d.cape_mean7<lo['cape'])
        return pd.Series(np.select([a,b],['suez_bab_low_cape_high','suez_bab_high_cape_low'],default='other'),
                         index=d.index).where(d[[r+'_mean7' for r in ROUTES]].notna().all(axis=1))

    # 5. 운임·통항 결합 상태와 상태별 표본 지지도
    d['flow_context']=flow(1/3)
    d['fare_flow_joint']=d.representative_regime+'|'+d.flow_context
    dr,_,_,_=continuity(d.assign(primary_eligible=d.primary_eligible&dev))
    sn=d.loc[dev,'representative_regime'].value_counts()
    sr=dr.state.value_counts()
    jn=d.loc[dev,'joint_state'].value_counts()
    d['state_development_n']=d.representative_regime.map(sn).fillna(0).astype(int)
    d['state_development_run_n']=d.representative_regime.map(sr).fillna(0).astype(int)
    d['state_support']=d.state_development_n.ge(5)&d.state_development_run_n.ge(3)&d.primary_eligible
    d['joint_development_n']=d.joint_state.map(jn).fillna(0).astype(int)
    d['joint_sparse_warning']=d.joint_development_n.lt(5)
    d['joint_unseen_development']=d.joint_development_n.eq(0)&d.primary_eligible
    save(root,'market_states',d)
    dump(root/'analysis/thresholds.json',{'schema':'c-regime-v4.1','development_n':int(dev.sum()),
         'calibration_period':['2023-01-01','2025-12-31'],'model_created_date':'2026-11-23','thresholds':t,
         'raw_thresholds':fit_raw(d[dev]),
         'boundary_equal_n':{f:int(d.loc[dev,f].round(9).isin(t[f]).sum()) for f in AXES},
         'flow_thresholds':flowthreshold,'boundary':'inputs and thresholds round9; equal goes middle',
         'actual_verified':False,'classification_basis':'retrospective_fixed_development'})

    # 6. 상태별 특징 요약(profile)과 상태 빈도
    profiles=[]
    metrics=FEATURES+[r+x for r in ROUTES for x in ('_mean7','_pct28','_log1p28','_deviation84')]
    for scope,sub in [('all',d[d.primary_eligible]),('development',d[dev]),('2026',d[d.primary_eligible & d.date.dt.year.eq(2026)])]:
        for state,group in sub.groupby('representative_regime'):
            for metric in metrics:
                v=group[metric].dropna()
                profiles.append({'scope':scope,'state':state,'metric':metric,'state_n':len(group),'n':len(v),
                                 'mean':v.mean(),'median':v.median(),'q25':v.quantile(.25),'q75':v.quantile(.75),
                                 'variance':v.var(),'min':v.min(),'max':v.max(),'sparse':len(group)<5,
                                 'definition_feature':metric in AXES})
    profiles=pd.DataFrame(profiles)
    save(root,'state_profiles',profiles)
    counts=[]
    for key in ['representative_regime','joint_state','fare_flow_joint']:
        for state,n in d.loc[d.primary_eligible,key].value_counts().items():counts.append({'classification':key,'state':state,'n':n,'sparse':n<5})
    counts=pd.DataFrame(counts)
    save(root,'state_counts',counts)

    # 7. 3축 27개 조합별 개발기간·2026년 관측 수
    import itertools
    combinations=[]
    for l,di,v in itertools.product(['low','middle','high'],['falling','sideways','rising'],['low','middle','high']):
        state='|'.join([l,di,v])
        a=int((d.loc[dev,'joint_state']==state).sum())
        b=int((d.loc[d.date.dt.year.eq(2026)&d.primary_eligible,'joint_state']==state).sum())
        combinations.append({'joint_state':state,'development_n':a,'explanation_2026_n':b,'total_n':a+b,
                             'development_sparse':a<5,'development_unobserved':a==0,'new_in_2026':a==0 and b>0})
    save(root,'joint27_counts',pd.DataFrame(combinations))

    # 8. 연속 구간·관측 간격·전환 행렬
    runs,trans,segments,connected=continuity(d)
    intervals=pd.DataFrame({'before_date':d.date.shift(),'date':d.date,'gap_days':d.gap_days,
                            'both_primary':d.primary_eligible&d.primary_eligible.shift(fill_value=False),
                            'included':connected,'state_changed':d.representative_regime.ne(d.representative_regime.shift())})
    intervals['exclusion_reason']=np.select([intervals.before_date.isna(),~intervals.both_primary,intervals.gap_days.gt(10)],['start','invalid','gap_gt10'],default='included')
    save(root,'observation_intervals',intervals)
    runs['repeat_state']=runs.state.duplicated(keep=False)
    save(root,'runs',runs)
    save(root,'transitions',trans)
    matrices=[]
    for scope,mask in [('all',d.primary_eligible),('development',dev),('2026',d.date.dt.year.eq(2026)&d.primary_eligible)]:
        pairs=pd.DataFrame({'from':d.representative_regime.shift(),'to':d.representative_regime})[connected & mask & mask.shift(fill_value=False)]
        c=pairs.groupby(['from','to']).size().reset_index(name='n')
        c['scope']=scope
        c['row_probability']=c.n/c.groupby('from').n.transform('sum')
        matrices.append(c)
        rr,tt,_,_=continuity(d.assign(primary_eligible=d.primary_eligible & mask))
        save(root,'runs_'+scope,rr)
    matrix=pd.concat(matrices,ignore_index=True)
    save(root,'transition_matrix',matrix)

    # 9. 전환 직전·직후 특징 변화와 비교 후보 선정
    ba=[]
    iqr=d.loc[dev,metrics].quantile(.75)-d.loc[dev,metrics].quantile(.25)
    for _,tr in trans.iterrows():
        i=int(tr['index'])
        seg=segments.iloc[i]
        pre=d[(d.index<i)&segments.eq(seg)].tail(4)
        post=d[(d.index>=i)&segments.eq(seg)].head(4)
        for metric in metrics:
            a,b=d.loc[i-1,metric],d.loc[i,metric]
            ba.append({'date':tr.date,'from_state':tr.from_state,'to_state':tr.to_state,'metric':metric,
                       'immediate_before':a,'immediate_after':b,'raw_change':b-a,'development_iqr':iqr[metric],
                       'change_iqr':(b-a)/iqr[metric] if iqr[metric]>0 else np.nan,
                       'pre_n':pre[metric].count(),'post_n':post[metric].count(),
                       'pre4_mean':pre[metric].mean() if pre[metric].count()==4 else np.nan,
                       'post4_mean':post[metric].mean() if post[metric].count()==4 else np.nan,
                       'mechanical_definition_feature':metric in AXES})
    ba=pd.DataFrame(ba)
    save(root,'transition_beforeafter',ba)
    largest=ba.loc[ba.change_iqr.abs().groupby(ba.date).idxmax(),['date','metric','raw_change','change_iqr']].rename(columns={'metric':'largest_change_feature'})
    trans=trans.merge(largest,on='date',how='left')
    save(root,'transitions',trans)
    candidates=trans.copy()
    freq=trans.groupby(['from_state','to_state']).size()
    candidates['pair_frequency']=[int(freq.loc[(r.from_state,r.to_state)]) for r in candidates.itertuples()]
    candidates['selected_frequency_pair']=candidates.pair_frequency.eq(candidates.pair_frequency.max())
    candidates['selected_largest_change']=candidates.change_iqr.abs().eq(candidates.change_iqr.abs().max())
    candidates['selection_reason']=np.select([candidates.selected_frequency_pair,candidates.selected_largest_change],['top_frequency_pair','largest_iqr_change'],default='not_selected')
    save(root,'transition_candidates',candidates)
    support=d.loc[d.primary_eligible,['representative_regime','state_development_n','state_development_run_n','state_support']].drop_duplicates()
    save(root,'state_support',support)

    # 10. 기존 사례 날짜의 상태 조회 (가장 가까운 날짜로 대체하지 않음)
    cases=pd.read_csv(root/'inputs/selected_cases.csv')
    case_rows=[]
    for c in cases.itertuples():
        for role,date in [('start',c.start),('end',c.end)]:
            exact=d[d.date.eq(pd.Timestamp(date))]
            if exact.empty:
                case_rows.append({'case_id':c.case_id,'role':c.role,'endpoint':role,'requested_date':date,'status':'not_KCCI_release_no_nearest_substitution'})
                continue
            r=exact.iloc[0]
            x={'case_id':c.case_id,'role':c.role,'endpoint':role,'requested_date':date,'status':'exact_release','date':r.date}
            x.update({k:r[k] for k in ['KCCI','representative_regime','joint_state','flow_context']+metrics[3:]})
            x['adjacent_transition']=bool(trans.date.eq(r.date).any())
            case_rows.append(x)
    save(root,'legacy_cases',pd.DataFrame(case_rows))

    # 11. 임계값·창·간격 기준을 바꾼 민감도 분석
    # 대안 기준도 같은 주 분석 표본 분모 유지
    sensitivity=[]
    for name,q,b,cal,gap in [('main',(1/3,2/3),1/3,False,10),('level_vol_25_75',(.25,.75),1/3,False,10),
                             ('direction_abs25',(1/3,2/3),.25,False,10),('direction_abs50',(1/3,2/3),.5,False,10),
                             ('calendar28',(1/3,2/3),1/3,True,10),('gap7',(1/3,2/3),1/3,False,7),('gap14',(1/3,2/3),1/3,False,14)]:
        alt=d.copy()
        if cal:alt['change_4_release']=alt.direction_cal28
        at=fit(alt[dev],q,b)
        al=label(alt,at)
        alt['representative_regime']=(al.level_state+'|'+al.direction_state).where(alt.primary_eligible & al.ne('NA').all(axis=1))
        rr,tt,_,_=continuity(alt,gap=gap)
        valid=d.primary_eligible & alt.representative_regime.notna()
        sensitivity.append({'alternative':name,'fixed_primary_denominator':int(d.primary_eligible.sum()),'paired_n':int(valid.sum()),
                            'changed_representative_n':int((alt.loc[valid,'representative_regime']!=d.loc[valid,'representative_regime']).sum()),
                            'missing_alternative_n':int((d.primary_eligible&~valid).sum()),'runs':len(rr),'transitions':len(tt),
                            'thresholds':json.dumps(at)})
    save(root,'sensitivity',pd.DataFrame(sensitivity))

    # 12. 운임 상태 안에서 통항 상황으로 나눈 기술 요약
    flowrows=[]
    for state,g in d[d.primary_eligible].groupby('representative_regime'):
        for context,z in g.groupby('flow_context'):
            flowrows.append({'state':state,'flow_context':context,'n':len(z),'sparse':len(z)<5,'example_date':z.date.iloc[0],
                             'panama_mean7_median':z.panama_mean7.median(),'route_dispersion_median':z.route_dispersion.median(),
                             'ccfi_std8_median':z.ccfi_std8.median(),
                             'interpretation':'descriptive subdivision; flow defining variables are mechanical; other differences not causal validation'})
    save(root,'flow_added_value',pd.DataFrame(flowrows))
    jr,jt,_,_=continuity(d,state='fare_flow_joint')
    flowsummary={'fare_transitions':len(trans),'fare_flow_transitions':len(jt),'fare_runs':len(runs),'fare_flow_runs':len(jr),
                 'flow_25_75_changed_same_denominator':int((flow(.25)[d.primary_eligible]!=d.flow_context[d.primary_eligible]).sum()),
                 'denominator':int(d.primary_eligible.sum()),'historical_publication_verified_n':0,
                 'uncertainty':'retrospective acquisition snapshot; no verified historical availability; no independent validation of defining flow differences'}
    dump(root/'analysis/flow_summary.json',flowsummary)

    # 13. SCFI·CCFI 발표일 정렬 비교
    alignment(root,d,native)

    # 14. 원 KCCI 시계열로 대표 산식 독립 재계산과 2026년 변형 불변성 검증
    raw=d.KCCI.astype(float)
    log1=np.log(raw/raw.shift())
    checks += [{'check':'four_release_log','max_abs_error':float((np.log(raw/raw.shift(4))-d.change_4_release).abs().max())},
               {'check':'eight_release_sample_sd','max_abs_error':float((log1.rolling(8).std(ddof=1)-d.volatility_8_release).abs().max())}]
    perturbed=d.copy()
    perturbed.loc[d.date.dt.year.eq(2026),AXES]*=17
    checks.append({'check':'2026_perturbation_threshold_invariance','passed':fit(perturbed[dev])==t})
    checks.append({'check':'2026_perturbation_development_states_invariance','passed':label(perturbed,t).loc[dev].equals(labs.loc[dev])})
    save(root,'independent_checks',pd.DataFrame(checks))

    # 15. 최신 상태·전체 요약과 대시보드용 파일
    latest=d[d.primary_eligible].iloc[-1]
    source=d.iloc[-1]
    dump(root/'analysis/latest_state.json',{'schema':'c-regime-v4.1','latest_complete':latest.to_dict(),'latest_source':source.to_dict(),
                                            'actual_verified':False,'information_mode_flow_available':False})
    summary={'schema':'c-regime-v4.1','rows':len(d),'unique_dates':d.date.nunique(),'development_n':int(dev.sum()),
             'primary_n':int(d.primary_eligible.sum()),'explanation_2026_n':int((d.primary_eligible&d.date.dt.year.eq(2026)).sum()),
             'thresholds':t,'observed_representative_states':d.representative_regime.nunique(),'joint_observed':d.joint_state.nunique(),
             'runs':len(runs),'transitions':len(trans),'gap_breaks':int(d.gap_break.sum()),
             'excluded_gap_state_changes':int((intervals.both_primary&intervals.gap_days.gt(10)&intervals.state_changed).sum()),
             'invalid_rows':int((~d.primary_eligible).sum()),'latest_complete_date':latest.date,'latest_complete_KCCI':latest.KCCI,
             'latest_representative':latest.representative_regime,'latest_joint':latest.joint_state,'latest_source_date':source.date,
             'latest_source_KCCI':source.KCCI,'flow':flowsummary,'actual_verified':False,
             'cluster_limitation':'42 candidates: zero passed prior stability criteria; no new clustering or prediction'}
    dump(root/'analysis/summary.json',summary)
    dashboard=root/'dashboard'
    dashboard.mkdir(exist_ok=True)
    shutil.copyfile(root/'analysis/market_states.csv',dashboard/'market_states.csv')
    dump(dashboard/'market_summary.json',summary)
    dump(dashboard/'market_contract.json',{'schema':'c-regime-v4.1','primary_key':'date','rows':201,'state_na':'CSV NA / JSON null',
         'scope':'retrospective fixed development','actual_verified':False,'information_mode_flow_available':False,
         'tables':['market_states.csv','market_summary.json'],
         'units':{'KCCI':'index points','change_4_release':'natural log ratio','volatility_8_release':'sample SD log return',
                  'mean7':'container vessel calls/day','pct28':'percent','log1p28':'log(1+mean7) difference'},
         'incomplete_latest_does_not_update_complete_state':True})
    contract=json.loads((dashboard/'market_contract.json').read_text(encoding='utf-8'))
    contract['field_definitions']={'partial_freight_state':'DEPRECATED engine legacy 3-axis string preserved; may contain NA tokens; never a complete state indicator; Query legacy alias differs',
                                   'partial_freight_joint_state':'canonical level|direction|volatility only if all three axes known; null otherwise; freight-only completeness does not imply primary_eligible',
                                   'partial_freight_axes':{'keys':['level_state','direction_state','volatility_state'],'values':'each may independently be null','CSV':'JSON encoded object','JSON':'native object'},
                                   'break_reason':'preserved deprecated alias for start_reason: why THIS run started, not why it ended',
                                   'start_reason':'start, invalid, gap, or state_change at THIS run start'}
    contract['state_support_caution']='minimum descriptive support only; middle|rising development n5/run4 is weak'
    dump(dashboard/'market_contract.json',contract)
    print(json.dumps(clean(summary),ensure_ascii=False))


def alignment(root,d,native):
    """SCFI·CCFI의 발표 가용일 가정(당일·+1일·+8일)별 KCCI 날짜 정렬과 비교"""
    # 1. 가용일 가정별로 KCCI 날짜에 쓸 수 있는 최신 지수 연결
    weekly=pd.read_csv(root/'inputs/weekly_indices.csv',parse_dates=['observed_date','provider_registration_date'])
    records=[]
    for series in ['SCFI','CCFI']:
        s=weekly[weekly.series.str.upper().eq(series)].sort_values('provider_registration_date').copy()
        n=native[native.series.eq(series)].set_index('date')
        for lag,mode in [(0,'A_observation'),(1,'B_assumed_plus1'),(8,'B_assumed_plus8')]:
            s['available']=s.provider_registration_date+pd.Timedelta(days=lag)
            for row in d.itertuples():
                candidates=s[s.available.le(row.date)]
                x={'date':row.date,'series':series,'mode':mode,'lag_days':lag,'actual_verified':False,
                   'primary_eligible':row.primary_eligible,'PortWatch_information_available':False}
                if len(candidates):
                    r=candidates.iloc[-1]
                    nd=n.loc[r.observed_date] if r.observed_date in n.index else None
                    age=(row.date-r.provider_registration_date).days
                    x.update({'provider_reference_date':r.provider_registration_date,'source_observed_date':r.observed_date,
                              'assumed_available_date':r.available,'age_days':age,'stale_ge10':age>=10,'usable_age_le14':age<=14,
                              'index_points':r.index_points if age<=14 else np.nan,
                              'log4':nd.log_obs4 if nd is not None and age<=14 else np.nan,
                              'elapsed4_days':nd.elapsed_obs4 if nd is not None else np.nan,
                              'cal28_log':nd.log_cal28_age14 if nd is not None and age<=14 else np.nan,
                              'cal28_elapsed_days':nd.elapsed_cal28 if nd is not None else np.nan,
                              'source_file':r.source_file,'source_value_cell':r.value_cell})
                records.append(x)
    a=pd.DataFrame(records)
    save(root,'date_alignment',a)
    a['source_reused_from_previous_KCCI']=a.groupby(['series','mode']).provider_reference_date.transform(lambda x:x.eq(x.shift()))
    save(root,'date_alignment',a)

    # 2. 관측일 기준(A)과 가정 가용일(B) 사이의 날짜·방향 변화 비교
    comparisons=[]
    for series in ['SCFI','CCFI']:
        base=a[a.series.eq(series)&a['mode'].eq('A_observation')].set_index('date')
        for mode in ['B_assumed_plus1','B_assumed_plus8']:
            z=a[a.series.eq(series)&a['mode'].eq(mode)].set_index('date')
            paired=base.log4.notna()&z.log4.notna()&base.primary_eligible
            changed=base.provider_reference_date.ne(z.provider_reference_date)&base.primary_eligible
            comparisons.append({'series':series,'mode':mode,'all_dates_n':len(base),
                                'all_source_date_changed_n':int(base.provider_reference_date.ne(z.provider_reference_date).sum()),
                                'all_source_date_same_n':int(base.provider_reference_date.eq(z.provider_reference_date).sum()),
                                'fixed_primary_denominator':int(base.primary_eligible.sum()),'paired_n':int(paired.sum()),
                                'source_date_changed_n':int(changed.sum()),
                                'direction_sign_changed_n':int((np.sign(base.loc[paired,'log4'])!=np.sign(z.loc[paired,'log4'])).sum()),
                                'unusable_n':int((base.primary_eligible&z.log4.isna()).sum()),'actual_verified':False})
    save(root,'alignment_comparison',pd.DataFrame(comparisons))
