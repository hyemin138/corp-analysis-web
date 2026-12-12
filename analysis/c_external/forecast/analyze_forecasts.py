"""
C 운임 예측 평가: 모델별 지표·사전에 정한 쌍대 비교·실패 원인 기술 진단
- 실행: 저장소 루트에서 python -m analysis.c_external.runner.run c-evaluate
- 입력: forecast/results/predictions_all.csv, asof_lag8_predictions.csv (c-fit 결과), forecast/inputs/forecast_features.csv
- 결과: forecast/results/ (model_metrics, paired_loss_tests, direction_intervals 등), forecast/dashboard/, results/summary.json
- 주의: 2025년 이후 실제값이 있는 행만 평가, 여러 비교는 Holm 보정 (보정 후 우월성 미확증)
"""
import sys
from pathlib import Path
from analysis.c_external.runner.runtime import area_root
ROOT=area_root("forecast")
import json,math
import numpy as np
import pandas as pd
from statsmodels.regression.linear_model import OLS
from analysis.c_external.forecast.forecast_data import savecsv,savejson


def metrics(g):
    """예측 행 묶음의 오차·방향·예측구간 지표 (실제 변화 0인 행은 방향 평가 제외)"""
    # 1. 오차와 상승·하락 방향 혼동행렬
    y=g.actual_y.to_numpy()
    p=g.prediction.to_numpy()
    e=y-p
    keep=y!=0
    up=y[keep]>0
    pu=p[keep]>0
    tp=int(np.sum(up&pu))
    tn=int(np.sum(~up&~pu))
    fp=int(np.sum(~up&pu))
    fn=int(np.sum(up&~pu))
    nr=tp+fn
    nd=tn+fp
    rise=tp/nr if nr else np.nan
    fall=tn/nd if nd else np.nan

    # 2. 80% 예측구간 포함률
    eligible=g.interval80_lower.notna()&g.interval80_upper.notna()
    pi=g[eligible]
    covered=(pi.actual_y>=pi.interval80_lower)&(pi.actual_y<=pi.interval80_upper)
    return {'n':len(g),'MAE':float(np.mean(abs(e))),'RMSE':float(np.sqrt(np.mean(e**2))),
            'MASE_target':float(np.mean(abs(e)/g.MASE_H28_scale)),'MASE_log1':float(np.mean(abs(e)/g.MASE_log1_scale)),
            'accuracy':float(np.mean(up==pu)) if len(up) else np.nan,'balanced_accuracy':(rise+fall)/2,
            'rise_recall':rise,'fall_recall':fall,'TP':tp,'FN':fn,'TN':tn,'FP':fp,
            'actual_flat_n':int(np.sum(~keep)),'zero_point_prediction_n':int(np.sum(p==0)),
            'pred_std':float(np.std(p,ddof=1)) if len(p)>1 else np.nan,'actual_std':float(np.std(y,ddof=1)) if len(y)>1 else np.nan,
            'pred_mean':float(np.mean(p)),'actual_mean':float(np.mean(y)),'interval_n':len(pi),
            'interval_coverage':float(covered.mean()) if len(pi) else np.nan,
            'interval_mean_width':float((pi.interval80_upper-pi.interval80_lower).mean()) if len(pi) else np.nan,
            'fallback_n':int(g.fallback.sum())}


def block_indices(n,length,B=5000,seed=20261123):
    """이동 블록 bootstrap 표본 위치 (블록 길이 length, 반복 B회, 고정 seed)"""
    rng=np.random.default_rng(seed)
    starts=rng.integers(0,n-length+1,size=(B,math.ceil(n/length)))
    idx=(starts[:,:,None]+np.arange(length)).reshape(B,-1)[:,:n]
    return idx


def paired(a,b,length=4):
    """두 손실 계열 차이(a-b)의 블록 bootstrap 신뢰구간·p값과 HAC 검정"""
    d=np.asarray(a)-np.asarray(b)
    n=len(d)
    idx=block_indices(n,length)
    boot=d[idx].mean(axis=1)
    fit=OLS(d,np.ones((n,1))).fit(cov_type='HAC',cov_kwds={'maxlags':3})
    centered=boot-d.mean()
    p=(1+int(np.sum(abs(centered)>=abs(d.mean()))))/(len(boot)+1)
    return {'n':n,'block_origins':length,'mean_loss_advantage':float(d.mean()),
            'bootstrap_CI_lower':float(np.quantile(boot,.025)),'bootstrap_CI_upper':float(np.quantile(boot,.975)),
            'bootstrap_p_two_sided':p,'HAC_p_two_sided':float(fit.pvalues[0]),
            'HAC_lower':float(fit.conf_int()[0,0]),'HAC_upper':float(fit.conf_int()[0,1])}


def holm(values):
    """Holm 다중비교 보정 p값"""
    order=np.argsort(values)
    n=len(values)
    adj=np.zeros(n)
    prev=0
    for j,i in enumerate(order):
        prev=max(prev,min(1.,values[i]*(n-j)))
        adj[i]=prev
    return adj


def main():
    """예측 평가 전체 실행과 결과·대시보드 파일 저장"""
    # 1. 예측 결과 읽기와 행별 오차·방향·구간
    p=pd.read_csv(ROOT/'results/predictions_all.csv',parse_dates=['origin','target_date','max_train_target_date','max_interval_calibration_target'])
    p['abs_error']=abs(p.actual_y-p.prediction)
    p['squared_error']=(p.actual_y-p.prediction)**2
    p['direction_correct']=(p.actual_y>0)==(p.prediction>0)
    p.loc[p.actual_y.eq(0)|~p.actual_available,'direction_correct']=False
    p['level_interval80_lower']=p.origin_level*np.exp(p.interval80_lower/100)
    p['level_interval80_upper']=p.origin_level*np.exp(p.interval80_upper/100)
    p['record_type']=np.where(p.actual_available,'HISTORICAL_BACKTEST','STALE_INPUT_RESEARCH_OUTLOOK_UNSCORED')
    p['point_direction']=np.where(p.prediction.eq(0),'FLAT',p.predicted_direction)

    # 2. 단계·모델별 지표와 Naive 대비 개선율
    actual=p[p.actual_available].copy()
    allrows=[]
    for (target,phase,model),g in actual.groupby(['target','phase','model_id']):allrows.append({'target':target,'phase':phase,'model_id':model,**metrics(g)})
    evals=actual[actual.origin>=pd.Timestamp('2025-01-01')]
    for (target,model),g in evals.groupby(['target','model_id']):allrows.append({'target':target,'phase':'EVAL_2025_2026','model_id':model,**metrics(g)})
    score=pd.DataFrame(allrows)
    for (target,phase),g in score.groupby(['target','phase']):
        naive=g[g.model_id.eq('NAIVE')].iloc[0].MAE
        score.loc[g.index,'improvement_vs_naive_pct']=100*(1-g.MAE/naive)
    savecsv('results/model_metrics.csv',score)

    # 3. 주 평가(EUMED 28일, 2025~2026) 손실의 사전 지정 쌍대 비교 (블록 길이 2·4·8)
    main=evals[evals.target.eq('EUMED_H28')].sort_values('origin')
    models=sorted(main.model_id.unique())
    truth=main[main.model_id.eq('RIDGE')].set_index('origin').actual_y
    losses=main.pivot(index='origin',columns='model_id',values='abs_error')
    pred=main.pivot(index='origin',columns='model_id',values='prediction')
    assert not losses.isna().any().any()
    comparisons=[('NAIVE','RIDGE'),('NAIVE','ARIMA'),('NAIVE','ETS'),('RIDGE','RIDGE_SCFI'),('RIDGE','RIDGE_CCFI'),('RIDGE','RIDGE_BRENT'),('RIDGE','RIDGE_BOTH')]
    rows=[]
    for base,model in comparisons:
        for L in [2,4,8]:rows.append({'baseline':base,'candidate':model,**paired(losses[base],losses[model],L)})
    tests=pd.DataFrame(rows)
    q=tests.block_origins.eq(4)
    tests.loc[q,'HAC_p_holm']=holm(tests.loc[q,'HAC_p_two_sided'].to_numpy())
    tests.loc[q,'bootstrap_p_holm']=holm(tests.loc[q,'bootstrap_p_two_sided'].to_numpy())
    savecsv('results/paired_loss_tests.csv',tests)

    # 4. 방향 정확도 신뢰구간과 '항상 하락' 기준 대비 우위
    direction=[]
    up=truth.to_numpy()>0
    down=~up
    for model in models:
        hit=((pred[model].to_numpy()>0)==up).astype(float)
        base=down.astype(float)
        idx=block_indices(len(hit),4)
        adv=(hit-base)[idx].mean(axis=1)
        acc=hit[idx].mean(axis=1)
        direction.append({'model_id':model,'n':len(hit),'correct':int(hit.sum()),'accuracy':float(hit.mean()),
                          'accuracy_CI_lower':float(np.quantile(acc,.025)),'accuracy_CI_upper':float(np.quantile(acc,.975)),
                          'always_down_accuracy':float(base.mean()),'advantage_pp':float((hit-base).mean()*100),
                          'advantage_CI_lower_pp':float(np.quantile(adv,.025)*100),'advantage_CI_upper_pp':float(np.quantile(adv,.975)*100)})
    savecsv('results/direction_intervals.csv',pd.DataFrame(direction))
    direction_pairs=[]
    for base,model in [('ALWAYS_DOWN','RIDGE'),('ALWAYS_DOWN','RIDGE_BRENT'),('RIDGE','RIDGE_BRENT'),('RIDGE','RIDGE_SCFI')]:
        h=((pred[model].to_numpy()>0)==up).astype(float)
        b=down.astype(float) if base=='ALWAYS_DOWN' else ((pred[base].to_numpy()>0)==up).astype(float)
        result=paired(h,b,4)
        # paired(h,b) 결과는 후보 방향 정답률에서 기준 정답률을 뺀 값
        direction_pairs.append({'baseline':base,'candidate':model,'effect_definition':'candidate_accuracy_minus_baseline',**result})
    dt=pd.DataFrame(direction_pairs)
    dt['HAC_p_holm_direction_family']=holm(dt.HAC_p_two_sided.to_numpy())
    savecsv('results/direction_paired_tests.csv',dt)

    # 5. Ridge 대 ARIMA·ETS 보조 비교
    secondary=pd.DataFrame([{'baseline':'RIDGE','candidate':model,'status':'secondary_direct_comparison',**paired(losses['RIDGE'],losses[model],4)} for model in ['ARIMA','ETS']])
    secondary['HAC_p_holm_secondary_family']=holm(secondary.HAC_p_two_sided.to_numpy())
    savecsv('results/secondary_vs_ridge_tests.csv',secondary)

    # 6. 시장상태(v4)별 성과 (기술 요약, 표본 10 미만 표시)
    groups=[]
    for axis in ['v4_level','v4_direction','v4_volatility']:
        for (phase,label,model),g in main.groupby(['phase',axis,'model_id'],dropna=False):groups.append({'axis':axis,'state':label,'phase':phase,'model_id':model,'state_basis_count':g.v4_state_basis.nunique(),'sparse_n_lt10':len(g)<10,**metrics(g)})
    joint=main.copy()
    joint['origin_regime']=joint.v4_level.fillna('NA')+'|'+joint.v4_direction.fillna('NA')
    for (phase,label,model),g in joint.groupby(['phase','origin_regime','model_id']):groups.append({'axis':'level_direction','state':label,'phase':phase,'model_id':model,'state_basis_count':g.v4_state_basis.nunique(),'sparse_n_lt10':len(g)<10,**metrics(g)})
    savecsv('results/regime_metrics.csv',pd.DataFrame(groups))

    # 7. 극단 변화 구간의 오차 기여와 Ridge 최대 오차 사례
    f=pd.read_csv(ROOT/'inputs/forecast_features.csv',parse_dates=['date','target_date'])
    early=f[f.target_date<pd.Timestamp('2025-01-01')].EUMED_y28.dropna().abs()
    extreme=float(early.quantile(.9))
    main['extreme']=main.actual_y.abs()>=extreme
    tail=[]
    for (model,flag),g in main.groupby(['model_id','extreme']):
        allm=main[main.model_id.eq(model)]
        tail.append({'model_id':model,'extreme':flag,'threshold_abs_y':extreme,'n':len(g),'MAE':float(g.abs_error.mean()),
                     'absolute_loss_share':float(g.abs_error.sum()/allm.abs_error.sum()),
                     'underprediction_abs_rate':float((g.prediction.abs()<g.actual_y.abs()).mean()),
                     'mean_abs_actual':float(g.actual_y.abs().mean()),'mean_abs_predicted':float(g.prediction.abs().mean())})
    savecsv('results/extreme_error_contributions.csv',pd.DataFrame(tail))
    errorcases=main[main.model_id.eq('RIDGE')].sort_values('abs_error',ascending=False).head(6).copy()
    savecsv('results/largest_ridge_errors.csv',errorcases)

    # 8. Brent 추가 시 방향 교정·손상과 크기 오차 비교
    base=main[main.model_id.eq('RIDGE')].set_index('origin')
    brent=main[main.model_id.eq('RIDGE_BRENT')].set_index('origin')
    b=pd.DataFrame({'actual_y':base.actual_y,'ridge':base.prediction,'brent':brent.prediction,'ridge_abs_error':base.abs_error,'brent_abs_error':brent.abs_error})
    b['ridge_correct']=(b.actual_y>0)==(b.ridge>0)
    b['brent_correct']=(b.actual_y>0)==(b.brent>0)
    b['category']=np.select([~b.ridge_correct&b.brent_correct,b.ridge_correct&~b.brent_correct,b.ridge_correct&b.brent_correct],['BR sign corrected','BR sign harmed','both correct'],default='both wrong')
    b['brent_extra_abs_loss']=b.brent_abs_error-b.ridge_abs_error
    savecsv('results/brent_sign_vs_magnitude.csv',b.reset_index())
    bsum=b.groupby('category').agg(n=('actual_y','size'),total_extra_abs_loss=('brent_extra_abs_loss','sum'),mean_extra_abs_loss=('brent_extra_abs_loss','mean')).reset_index()
    savecsv('results/brent_sign_vs_magnitude_summary.csv',bsum)

    # 9. 강건성 점검: 정확히 4발표 뒤 정답만, 대체값 없는 날짜만, 겹치지 않는 예측 시점만
    strict=main[main.actual_target_release_steps.eq(4)]
    savecsv('results/strict_four_release_subset_metrics.csv',pd.DataFrame([{'model_id':m,**metrics(g)} for m,g in strict.groupby('model_id')]))
    bad_dates=main[main.fallback==True].origin.unique()
    clean=main[~main.origin.isin(bad_dates)]
    savecsv('results/fallback_free_common_metrics.csv',pd.DataFrame([{'model_id':m,**metrics(g)} for m,g in clean.groupby('model_id')]))
    nonoverlap=[]
    dates=sorted(main.origin.unique())
    for offset in range(4):
        chosen=[]
        until=pd.Timestamp.min
        for date in dates[offset:]:
            g=main[main.origin.eq(date)]
            td=g.target_date.iloc[0]
            if date>until:
                chosen.append(date)
                until=td
        for model,g in main[main.origin.isin(chosen)].groupby('model_id'):nonoverlap.append({'start_offset':offset,'model_id':model,'nonoverlap_n':len(chosen),**metrics(g)})
    savecsv('results/nonoverlap_metrics.csv',pd.DataFrame(nonoverlap))

    # 10. 가용일 +8일 가정 민감도 (같은 예측 시점끼리 비교)
    lag=pd.read_csv(ROOT/'results/asof_lag8_predictions.csv',parse_dates=['origin','target_date'])
    ls=[]
    for model,g in lag.groupby('model_id'):
        g=g.merge(main[main.model_id.eq(model)][['origin','prediction','actual_y']],on='origin',suffixes=('_lag8','_base'),validate='one_to_one')
        ls.append({'model_id':model,'common_n':len(g),'base_MAE_same_n':float(np.mean(abs(g.actual_y_base-g.prediction_base))),
                   'lag8_MAE_same_n':float(np.mean(abs(g.actual_y_lag8-g.prediction_lag8))),
                   'base_accuracy_same_n':float(((g.actual_y_base>0)==(g.prediction_base>0)).mean()),
                   'lag8_accuracy_same_n':float(((g.actual_y_lag8>0)==(g.prediction_lag8>0)).mean()),
                   'direction_prediction_changed_n':int(((g.prediction_base>0)!=(g.prediction_lag8>0)).sum())})
    savecsv('results/asof_sensitivity_metrics.csv',pd.DataFrame(ls))
    savecsv('results/predictions_with_errors.csv',p)

    # 11. 0에 가까운 예측을 뺀 방향 정확도 (사후 수치 진단)
    near=[]
    for (phase,model),g in actual.groupby(['phase','model_id']):
        stable=g[g.prediction.abs()>=1e-6]
        near.append({'phase':phase,'model_id':model,'n':len(g),'abs_prediction_below_1e6_n':int((g.prediction.abs()<1e-6).sum()),
                     'direction_stable_n':len(stable),
                     'accuracy_excluding_near_zero':float(((stable.actual_y>0)==(stable.prediction>0)).mean()) if len(stable) else np.nan,
                     'posthoc_numerical_diagnostic':True})
    savecsv('results/near_zero_direction_sensitivity.csv',pd.DataFrame(near))

    # 12. 대시보드용 파일과 요약
    # 마지막 예측은 오래된 입력 기준의 연구용 전망이며 11월 9일 발행 예측이 아님
    future=p[(p.target.eq('EUMED_H28'))&p.origin.eq(p.origin.max())].copy()
    future['issue_date']='2026-11-23'
    future['actual_value_evaluation_status']='UNAVAILABLE_IN_SNAPSHOT_DO_NOT_SCORE'
    savecsv('dashboard/latest_research_forecasts.csv',future)
    savecsv('dashboard/forecasts.csv',p)
    savecsv('dashboard/model_metrics.csv',score)
    savecsv('dashboard/regime_metrics.csv',pd.DataFrame(groups))
    brief={'primary_eval_origins':len(truth),'years':main[main.model_id.eq('RIDGE')].groupby(main.origin.dt.year).size().to_dict(),
           'true_rises':int(up.sum()),'true_falls':int(down.sum()),'extreme_threshold':extreme,
           'extreme_origins':int(main[main.model_id.eq('RIDGE')].extreme.sum()),
           'original_68_replay':'BLOCKED_MISSING_RAW_PREDICTIONS','legacy_809_count_arithmetic':55/68,
           'v5_independent_QA':'PENDING_CLAUDE',
           'primary_metrics':score[(score.target=='EUMED_H28')&(score.phase=='EVAL_2025_2026')].replace({np.nan:None}).to_dict('records'),
           'brent_sign_categories':bsum.to_dict('records')}
    savejson('results/summary.json',brief)
    print(json.dumps({k:v for k,v in brief.items() if k not in ['primary_metrics','brent_sign_categories']},default=str))


if __name__=='__main__':main()
