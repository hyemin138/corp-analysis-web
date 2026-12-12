"""
C 예측 사후 진단: 외부 지표 가용일 가정(+1일 대 +8일)의 영향만 분리
- 실행: c-evaluate 단계에서 analyze_forecasts 다음에 자동 실행
- 입력: forecast/inputs/forecast_features.csv, forecast_features_lag8.csv
- 결과: forecast/results/asof_fixed_train_rows.csv, asof_fixed_train_metrics.csv,
        forecast/audit/asof_fixed_train_diagnostic.json
- 주의: 두 가정의 학습·평가 날짜를 똑같이 고정한 사후 진단이며 주 예측 결과는 바꾸지 않음
"""
import pandas as pd
from analysis.c_external.forecast.forecast_models import ROOT,mature,ridge_fit_predict
from analysis.c_external.forecast.forecast_data import FEATURES,savecsv,savejson


def main():
    """같은 학습 표본으로 두 가정의 Ridge 예측 비교와 결과 저장"""
    # 1. 두 특징표와 공통 완비 행
    a=pd.read_csv(ROOT/'inputs/forecast_features.csv',parse_dates=['date','target_date'])
    b=pd.read_csv(ROOT/'inputs/forecast_features_lag8.csv',parse_dates=['date','target_date'])
    common=a.features_complete & b.features_complete
    rows=[]

    # 2. 2025년 이후 예측 시점마다 같은 학습 행으로 두 번 적합
    for i,r in a.iterrows():
        if r.date<pd.Timestamp('2025-01-01') or not common.iloc[i] or pd.isna(r.target_date):continue
        mask=mature(a,r.date)&common
        if mask.sum()<52:continue
        for model in ['RIDGE','RIDGE_SCFI','RIDGE_CCFI','RIDGE_BOTH','RIDGE_FX','RIDGE_BRENT']:
            cols=FEATURES[model]
            p,_=ridge_fit_predict(a.loc[mask,cols],a.loc[mask,'EUMED_y28'],a.loc[i,cols])
            q,_=ridge_fit_predict(b.loc[mask,cols],b.loc[mask,'EUMED_y28'],b.loc[i,cols])
            rows.append({'origin':r.date,'target_date':r.target_date,'model_id':model,'actual_y':r.EUMED_y28,
                         'base_prediction_same_train':p,'lag8_prediction_same_train':q,
                         'identical_training_n':int(mask.sum()),'max_train_target':a.loc[mask,'target_date'].max()})
    out=pd.DataFrame(rows)
    savecsv('results/asof_fixed_train_rows.csv',out)

    # 3. 모델별 MAE·방향 정확도·예측 차이 요약
    s=[]
    for model,g in out.groupby('model_id'):
        s.append({'model_id':model,'common_train_test_n':len(g),
                  'base_MAE':abs(g.actual_y-g.base_prediction_same_train).mean(),
                  'lag8_MAE':abs(g.actual_y-g.lag8_prediction_same_train).mean(),
                  'base_accuracy':((g.actual_y>0)==(g.base_prediction_same_train>0)).mean(),
                  'lag8_accuracy':((g.actual_y>0)==(g.lag8_prediction_same_train>0)).mean(),
                  'max_prediction_difference':abs(g.base_prediction_same_train-g.lag8_prediction_same_train).max(),
                  'direction_changed_n':int(((g.base_prediction_same_train>0)!=(g.lag8_prediction_same_train>0)).sum())})
    savecsv('results/asof_fixed_train_metrics.csv',pd.DataFrame(s))
    savejson('audit/asof_fixed_train_diagnostic.json',{'purpose':'isolate availability feature shift from common training cohort shift',
                                                       'posthoc_diagnostic':True,'does_not_change_main_predictions':True,
                                                       'additional_closed_form_ridge_fits':2*len(out)})


if __name__=='__main__':main()
