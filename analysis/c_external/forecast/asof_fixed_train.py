"""Post-analysis timing diagnostic: hold BOTH train and test dates identical."""
import pandas as pd
from analysis.c_external.forecast.forecast_models import ROOT,mature,ridge_fit_predict
from analysis.c_external.forecast.forecast_data import FEATURES,savecsv,savejson
def main():
    a=pd.read_csv(ROOT/'inputs/forecast_features.csv',parse_dates=['date','target_date']);b=pd.read_csv(ROOT/'inputs/forecast_features_lag8.csv',parse_dates=['date','target_date'])
    common=a.features_complete & b.features_complete;rows=[]
    for i,r in a.iterrows():
        if r.date<pd.Timestamp('2025-01-01') or not common.iloc[i] or pd.isna(r.target_date):continue
        mask=mature(a,r.date)&common
        if mask.sum()<52:continue
        for model in ['RIDGE','RIDGE_SCFI','RIDGE_CCFI','RIDGE_BOTH','RIDGE_FX','RIDGE_BRENT']:
            cols=FEATURES[model];p,_=ridge_fit_predict(a.loc[mask,cols],a.loc[mask,'EUMED_y28'],a.loc[i,cols]);q,_=ridge_fit_predict(b.loc[mask,cols],b.loc[mask,'EUMED_y28'],b.loc[i,cols])
            rows.append({'origin':r.date,'target_date':r.target_date,'model_id':model,'actual_y':r.EUMED_y28,'base_prediction_same_train':p,'lag8_prediction_same_train':q,'identical_training_n':int(mask.sum()),'max_train_target':a.loc[mask,'target_date'].max()})
    out=pd.DataFrame(rows);savecsv('results/asof_fixed_train_rows.csv',out);s=[]
    for model,g in out.groupby('model_id'):
        s.append({'model_id':model,'common_train_test_n':len(g),'base_MAE':abs(g.actual_y-g.base_prediction_same_train).mean(),'lag8_MAE':abs(g.actual_y-g.lag8_prediction_same_train).mean(),'base_accuracy':((g.actual_y>0)==(g.base_prediction_same_train>0)).mean(),'lag8_accuracy':((g.actual_y>0)==(g.lag8_prediction_same_train>0)).mean(),'max_prediction_difference':abs(g.base_prediction_same_train-g.lag8_prediction_same_train).max(),'direction_changed_n':int(((g.base_prediction_same_train>0)!=(g.lag8_prediction_same_train>0)).sum())})
    savecsv('results/asof_fixed_train_metrics.csv',pd.DataFrame(s));savejson('audit/asof_fixed_train_diagnostic.json',{'purpose':'isolate availability feature shift from common training cohort shift','posthoc_diagnostic':True,'does_not_change_main_predictions':True,'additional_closed_form_ridge_fits':2*len(out)})
if __name__=='__main__':main()
