"""
C 운임 예측 모델: 11개 사양(Naive·Momentum·Ridge 7종·ARIMA·ETS)의 시점별 학습·예측·80% 구간
- 실행: 저장소 루트에서 python -m analysis.c_external.runner.run c-fit
- 입력: forecast/inputs/forecast_features.csv, forecast_features_lag8.csv (c-features 결과), forecast/RESEARCH_DESIGN.md
- 결과: forecast/results/predictions_all.csv, asof_lag8_predictions.csv, 튜닝 결과, forecast/audit/ (설계 잠금·적합 기록)
- 주의: 예측 시점 이전에 정답이 확정된 행만 학습(성숙 조건), 표준화는 학습 행 기준,
        ARIMA·ETS 사양은 2025년 이전 개발 8원점에서 고정
"""
import os,sys
# 수치 계산 재현을 위한 단일 스레드 고정
os.environ.setdefault('OMP_NUM_THREADS','1')
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('MKL_NUM_THREADS','1')
from pathlib import Path
from analysis.c_external.runner.runtime import area_root
ROOT=area_root("forecast")
import json,hashlib,warnings,time,math
import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from analysis.c_external.forecast.forecast_data import FEATURES,savecsv,savejson,sha

# ============================ [설정] ============================
ARIMA_CANDIDATES=[(0,1,0),(1,1,0),(0,1,1),(1,1,1)]   # ARIMA 후보 차수
ETS_CANDIDATES=['none','damped_add']                 # ETS 후보 (추세 없음, 감쇠 가법 추세)
# ===============================================================


def load():
    """특징·정답 표 읽기"""
    d=pd.read_csv(ROOT/'inputs/forecast_features.csv',parse_dates=['date','target_date','next_target_date','nominal_target_date'])
    return d


def mature(d,origin,target_date='target_date'):
    """예측 시점에 이미 정답이 확정된 학습 가능 행 (성숙 조건)"""
    return d.features_complete & d[target_date].notna() & (d[target_date]<origin) & (d.date<origin)


def ridge_fit_predict(X,y,x,alpha=10.):
    """학습 행 기준 표준화 후 Ridge 적합과 한 시점 예측, 적합 정보"""
    X=np.asarray(X,float)
    y=np.asarray(y,float)
    x=np.asarray(x,float)
    mu=X.mean(0)
    sd=X.std(0)
    sd=np.where(sd==0,1.,sd)
    z=(X-mu)/sd
    coef=np.linalg.solve(z.T@z+alpha*np.eye(X.shape[1]),z.T@(y-y.mean()))
    return float(y.mean()+((x-mu)/sd)@coef),{'mean':mu.tolist(),'scale':sd.tolist(),'coefficients':coef.tolist(),'intercept':float(y.mean()),'alpha':alpha}


def ts_forecast(levels,family,param):
    """로그 운임 수준에 ARIMA·ETS 적합 후 1·4발표 뒤 변화 예측 (수렴 실패 시 오류)"""
    log=np.log(np.asarray(levels,float))
    notes=[]
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        if family=='ARIMA':
            fit=ARIMA(log,order=tuple(param),trend='n',enforce_stationarity=True,enforce_invertibility=True).fit(method_kwargs={'maxiter':150})
            converged=bool(fit.mle_retvals.get('converged',True))
        else:
            fit=ExponentialSmoothing(log,trend='add' if param=='damped_add' else None,damped_trend=param=='damped_add',
                                     seasonal=None,initialization_method='estimated').fit(optimized=True,use_brute=False)
            converged=bool(getattr(fit,'mle_retvals',{}).get('success',True))
        values=np.asarray(fit.forecast(4))
        notes=[type(x.message).__name__+': '+str(x.message) for x in w]
    if not converged or not np.isfinite(values).all():raise ValueError('Nonconvergence or nonfinite forecast')
    return {1:float(100*(values[0]-log[-1])),4:float(100*(values[3]-log[-1]))},notes


def freeze(d):
    """예측 시점 계획·사양 선택 원점과 설계 잠금(design lock) 기록·대조"""
    # 1. 학습 행 52개 이상인 예측 시점 계획과 사양 선택용 개발 원점 8개
    plans=[]
    for i,r in d.iterrows():
        n=int(mature(d,r.date).sum())
        if r.features_complete and n>=52:plans.append({'row_index':i,'date':r.date,'target_date':r.target_date,'mature_n':n,'known_label':bool(pd.notna(r.target_date))})
    plan=pd.DataFrame(plans)
    selection=plan[(plan.date>=pd.Timestamp('2024-01-01'))&(plan.target_date<pd.Timestamp('2025-01-01'))].iloc[::4].tail(8)

    # 2. 설계 설정 (입력·설계 문서·코드 해시 포함)
    config={'version':'C_FORECAST_V5.1','horizon_days':28,'tolerance_days':3,'maturity':'target_date < origin','min_train':52,
            'alpha':10,'forecast_step_fixed_without_future_schedule':4,'ARIMA_candidates':ARIMA_CANDIDATES,'ETS_candidates':ETS_CANDIDATES,
            'selection_origins':selection.date.dt.strftime('%Y-%m-%d').tolist(),'selection_information_cutoff':'2025-01-01',
            'pre_lock_models':{'ARIMA':[1,1,0],'ETS':'none'},'pi_start':'2025-01-01','pi_min_mature_residuals':20,'pi_coverage':.8,
            'features':FEATURES,'bootstrap':{'seed':20261123,'block':4,'replicates':5000},
            'source_hashes':{p.name:sha(p) for p in sorted((ROOT/'inputs').glob('*')) if p.is_file()},
            'design_hash':sha(ROOT/'RESEARCH_DESIGN.md'),'code_hash':sha(__file__),'actual_verified':False,'qa':'PENDING_CLAUDE'}

    # 3. 기존 잠금이 있으면 설계 변경 여부와 승인된 코드 이식 연쇄 확인, 없으면 새 잠금 저장
    lock=ROOT/'audit/design_lock.json'
    if lock.exists():
        original=json.loads(lock.read_text(encoding='utf-8'))
        current=json.loads(json.dumps(config,default=str))
        if original!=current:
            amendment_path=ROOT/'audit/implementation_amendment.json'
            correction=json.loads(amendment_path.read_text(encoding='utf-8')) if amendment_path.exists() else {}
            without_code=dict(current)
            without_code['code_hash']=original['code_hash']
            if original!=without_code:raise ValueError('Design or input specification changed after lock')
            port=json.loads((ROOT/'audit/port_amendment.json').read_text(encoding='utf8'))
            if correction.get('old_code_hash')!=original['code_hash'] or correction.get('new_code_hash')!=port['source_code_sha256'] or current['code_hash']!=port['transported_code_sha256']:raise ValueError('Unapproved code transport after fit lock')
            savejson('audit/design_lock_current.json',current)
    else:savejson('audit/design_lock.json',config)
    savecsv('audit/origin_plan.csv',plan)
    return plan,selection,config


def select(d,selection):
    """개발 원점 8개의 28일 예측 MAE로 ARIMA·ETS 사양 선택 (실패 없는 후보 중 최소 MAE)"""
    # 1. 후보별 개발 원점 예측 오차
    scores=[]
    for family,candidates in [('ARIMA',ARIMA_CANDIDATES),('ETS',ETS_CANDIDATES)]:
        for order,param in enumerate(candidates):
            errors=[]
            failures=0
            for row in selection.itertuples():
                i=row.row_index
                failed=False
                try:
                    pred,notes=ts_forecast(d.EUMED.iloc[:i+1],family,param)
                    value=pred[4]
                except Exception as e:
                    failures+=1
                    failed=True
                    value=0.
                    notes=[str(e)]
                errors.append(abs(d.iloc[i].EUMED_y28-value))
                scores.append({'family':family,'candidate':json.dumps(param),'candidate_order':order,'origin':row.date,'target_date':row.target_date,
                               'absolute_error':errors[-1],'failed':failed,'warning':'; '.join(notes),'prediction':value})
    score=pd.DataFrame(scores)
    agg=score.groupby(['family','candidate','candidate_order'],as_index=False).agg(MAE=('absolute_error','mean'),n=('absolute_error','size'),failed_fits=('failed','sum'))

    # 2. 계열별 최종 사양
    params={}
    for family in ['ARIMA','ETS']:
        pool=agg[agg.family.eq(family)&agg.failed_fits.eq(0)]
        if pool.empty:raise ValueError('No eligible finite '+family+' candidate')
        chosen=pool.sort_values(['MAE','candidate_order']).iloc[0]
        params[family]=json.loads(chosen.candidate)
    savecsv('results/development_tuning_rows.csv',score)
    savecsv('results/development_tuning_scores.csv',agg)
    savejson('results/selected_parameters.json',params)
    return params


def interval(history,origin):
    """2025년 이후 이미 확정된 과거 오차로 만든 80% 예측구간 반폭 (과거 오차 20개 미만이면 없음)"""
    past=[abs(h['actual_y']-h['prediction']) for h in history if h['origin']>=pd.Timestamp('2025-01-01') and pd.notna(h['target_date']) and h['target_date']<origin]
    maxdate=max([h['target_date'] for h in history if h['origin']>=pd.Timestamp('2025-01-01') and pd.notna(h['target_date']) and h['target_date']<origin],default=pd.NaT)
    if len(past)<20:return np.nan,len(past),maxdate
    k=min(len(past),math.ceil((len(past)+1)*.8))
    return float(np.sort(past)[k-1]),len(past),maxdate


def run(d,plan,params):
    """예측 시점마다 모든 모델의 학습·예측과 예측 행 저장"""
    output=[]
    fit_audit=[]
    ts_log=[]
    hist={}
    start=time.perf_counter()
    targets=[('EUMED_H28','EUMED_y28','target_date','EUMED',4),('EUMED_NEXT','EUMED_next_y','next_target_date','EUMED',1),('KCCI_H28','KCCI_y28','target_date','KCCI',4)]
    for pr in plan.itertuples():
        i=pr.row_index
        r=d.iloc[i]
        origin=r.date
        phase='EXPLORATORY_2026' if origin.year>=2026 else 'EXPLORATORY_2025' if origin.year==2025 else 'DEVELOPMENT_DEFAULT_PARAMETERS'

        # 1. ARIMA·ETS 예측 (2025년 이전은 기본 사양, 실패 시 0 대체 표시)
        ts={}
        for level in ['EUMED','KCCI']:
            for family in ['ARIMA','ETS']:
                param=params[family] if origin>=pd.Timestamp('2025-01-01') else ((1,1,0) if family=='ARIMA' else 'none')
                try:
                    values,notes=ts_forecast(d[level].iloc[:i+1],family,param)
                    fallback=False
                except Exception as exc:
                    values={1:0.,4:0.}
                    notes=[type(exc).__name__+': '+str(exc)]
                    fallback=True
                ts[level,family]=values
                ts_log.append({'origin':origin,'series':level,'family':family,'parameters':json.dumps(param),'n_levels':i+1,
                               'observation_max':origin,'fallback':fallback,'warning':'; '.join(notes)})

        # 2. 목표별 학습 행과 모델별 예측
        for target,ycol,datecol,level,step in targets:
            mask=mature(d,origin,datecol)
            train=d[mask]
            y=train[ycol].to_numpy()
            if len(train)<52:continue
            ytrue=r[ycol]
            targetdate=r[datecol]
            observed=pd.notna(targetdate) and pd.notna(ytrue)
            models={'NAIVE':0.,'RIDGE':None,'ARIMA':ts[level,'ARIMA'][step],'ETS':ts[level,'ETS'][step]}
            if target=='EUMED_H28':models.update({'MOMENTUM':float(r.eumed_r4),**{m:None for m in FEATURES if m!='RIDGE'}})
            for model,pred in models.items():
                # 2-1. Ridge 계열 적합과 적합 기록
                feature_names=[]
                fitmeta={}
                if model.startswith('RIDGE'):
                    feature_names=[c.replace('eumed_','kcci_') if level=='KCCI' else c for c in FEATURES[model]]
                    pred,fitmeta=ridge_fit_predict(train[feature_names],y,r[feature_names])
                    fit_audit.append({'origin':origin,'target':target,'model':model,'training_row_dates':train.date.dt.strftime('%Y-%m-%d').tolist(),
                                      'latest_train_target_date':train[datecol].max(),'train_rows':len(train),'features':feature_names,
                                      'scaler_observation_max':train.date.max(),'state_not_used_as_predictor':True,**fitmeta})

                # 2-2. 예측구간·평가 척도와 예측 행
                key=(target,model)
                history=hist.setdefault(key,[])
                half,ncal,maxcal=interval(history,origin)
                base_scale=float(np.mean(abs(y)))
                level_scale=float(np.mean(abs(100*np.diff(np.log(d[level].iloc[:i+1])))))
                row={'model_id':model,'model_version':'v5.1','target':target,'origin':origin,
                     'nominal_target_date':origin+pd.Timedelta(days=28) if step==4 else pd.NaT,'target_date':targetdate,
                     'actual_available':bool(observed),'actual_y':float(ytrue) if observed else np.nan,'prediction':float(pred),
                     'origin_level':float(r[level]),'predicted_level':float(r[level]*np.exp(pred/100)),
                     'actual_level':float(r[level]*np.exp(ytrue/100)) if observed else np.nan,
                     'predicted_direction':'UP' if pred>0 else 'DOWN',
                     'actual_direction':'UP' if observed and ytrue>0 else 'DOWN' if observed and ytrue<0 else 'FLAT' if observed else 'UNKNOWN',
                     'phase':phase,'train_rows':len(train),'max_train_target_date':train[datecol].max(),
                     'train_hash':hashlib.sha256(','.join(train.date.dt.strftime('%Y-%m-%d')).encode()).hexdigest(),
                     'MASE_H28_scale':base_scale,'MASE_log1_scale':level_scale,
                     'interval80_lower':pred-half if np.isfinite(half) else np.nan,'interval80_upper':pred+half if np.isfinite(half) else np.nan,
                     'interval_calibration_n':ncal,'max_interval_calibration_target':maxcal,'nominal_model_steps':step,
                     'actual_target_release_steps':r.target_release_steps if step==4 else 1,
                     'horizon_days':(targetdate-origin).days if observed else np.nan,'input_vintage_verified':False,
                     'created_on':'2026-11-23','latest_snapshot_date':str(d.date.max().date()),
                     'stale_origin_days_at_creation':(pd.Timestamp('2026-11-23')-origin).days,
                     'v4_level':r.v4_level_state,'v4_direction':r.v4_direction_state,'v4_volatility':r.v4_volatility_state,
                     'v4_state_basis':r.v4_state_basis,'v4_state_calibration_n':r.v4_calibration_n,
                     'exogenous_features':','.join(feature_names[2:]) if len(feature_names)>2 else '',
                     'fallback':next((x['fallback'] for x in reversed(ts_log) if x['origin']==origin and x['series']==level and x['family']==model),False)}
                output.append(row)
                if observed:history.append({'origin':origin,'target_date':targetdate,'actual_y':ytrue,'prediction':pred})
        if i%20==0:print('forecast origin',origin.date(),'rows',len(output),flush=True)

    # 3. 예측 행과 적합·실행 기록 저장
    p=pd.DataFrame(output)
    savecsv('results/predictions_all.csv',p)
    savejson('audit/ridge_fit_audit.json',fit_audit)
    savecsv('audit/statistical_fit_log.csv',pd.DataFrame(ts_log))
    savejson('audit/run_runtime.json',{'seconds':time.perf_counter()-start,'prediction_rows':len(p),'statistical_fits':len(ts_log),
                                       'ridge_fits':len(fit_audit),'statistical_fallbacks':sum(x['fallback'] for x in ts_log)})
    return p


def lag_sensitivity(d):
    """외부 지표 가용일 +8일 가정의 Ridge 계열 예측 (2025년 이후)"""
    lag=pd.read_csv(ROOT/'inputs/forecast_features_lag8.csv',parse_dates=['date','target_date'])
    out=[]
    for a in lag[lag.date>=pd.Timestamp('2025-01-01')].itertuples():
        if not a.features_complete or pd.isna(a.target_date):continue
        tr=lag[mature(lag,a.date)]
        if len(tr)<52:continue
        for model in ['RIDGE','RIDGE_SCFI','RIDGE_CCFI','RIDGE_BOTH','RIDGE_FX','RIDGE_BRENT']:
            cols=FEATURES[model]
            pred,meta=ridge_fit_predict(tr[cols],tr.EUMED_y28,lag.loc[lag.date.eq(a.date),cols].iloc[0])
            out.append({'origin':a.date,'target_date':a.target_date,'model_id':model,'actual_y':a.EUMED_y28,'prediction':pred,
                        'train_rows':len(tr),'max_train_target_date':tr.target_date.max(),'availability_shift_days':8})
    savecsv('results/asof_lag8_predictions.csv',pd.DataFrame(out))


def main():
    """설계 잠금 → 사양 선택 → 전체 예측 → 가용일 민감도 순서 실행"""
    d=load()
    plan,selection,config=freeze(d)
    params=select(d,selection)
    print('selected',params,flush=True)
    run(d,plan,params)
    lag_sensitivity(d)


if __name__=='__main__':main()
