import hashlib
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
import pandas as pd
from research import guards, reproduce


class GuardTests(unittest.TestCase):
    def test_wrong_sign_unknown_convention_and_duplicate_period_rejected(self):
        frame = pd.DataFrame([{'company_id':'fixture','period_type':'FY','year':2025,
                               'revenue':100,'cogs':-70,'gp':30,
                               'cogs_sign_convention':'reported positive cost; revenue - cogs = GP'}])
        with self.assertRaises(ValueError): guards.accounting(frame)
        frame['cogs_sign_convention']='unknown'
        with self.assertRaises(ValueError): guards.accounting(frame)
        frame['cogs_sign_convention']='reported signed expense (negative); revenue + cogs = GP'
        guards.accounting(frame)
        with self.assertRaises(ValueError): guards.accounting(pd.concat([frame,frame]))
        frame['gp']=np.nan
        guards.accounting(frame)  # genuine missing stays missing

    def test_m9_scope_and_unselected_company_rejected(self):
        fy = pd.DataFrame([{'company_id':'fixture','scope':'consolidated','period_type':'FY',
                            'year':2024,'revenue':100,'cogs':70,'gp':30,
                            'cogs_sign_convention':'reported positive cost; revenue - cogs = GP'}])
        for scope,company in [('separate','fixture'),('consolidated','outside')]:
            m9=fy.assign(scope=scope,company_id=company,period_type='M9')
            module=SimpleNamespace(peer_table=lambda:pd.DataFrame([{'company_id':'fixture','analysis_included':True}]),
                                   read=lambda name:fy.copy() if name=='financial_panel.csv' else m9.copy())
            with self.assertRaises(ValueError): guards.a_metrics(module)

    def test_cfo_cannot_absorb_large_wc_error(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);(root/'logs').mkdir()
            rows=[]
            for number,label,current,prior in [(1,'당기순이익',1000,500),(2,'조정항목',2000,1000),
                                               (32,'영업활동관련자산',-1000,-500),(46,'영업으로부터',2000,1000)]:
                rows.append({'file':'finance_taewoong_q3_notes.html','row':number,'account':label,
                             'current_krw':current,'prior_krw':prior,'delta_krw':current-prior})
            for number,current,prior in [(0,100,100),(1,2311,800)]:
                rows.append({'file':'finance_taewoong_q3_cfs.html','row':number,'account':'synthetic',
                             'current_krw':current,'prior_krw':prior,'delta_krw':current-prior})
            path=root/'logs/financial_cfo_source_rows.csv'
            pd.DataFrame(rows).to_csv(path,index=False)
            guards.a_cfo(root)
            rows[2]['current_krw']+=999999999
            pd.DataFrame(rows).to_csv(path,index=False)
            with self.assertRaises(ValueError): guards.a_cfo(root)

    def test_changed_input_hash_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);p=root/'synthetic.txt';p.write_text('original')
            spec={'inputs':[{'area':'a','path':'synthetic.txt','sha256':hashlib.sha256(p.read_bytes()).hexdigest()}]}
            with patch.object(reproduce,'specification',return_value=spec):
                reproduce.verify_inputs(root,'a')
                p.write_text('changed')
                with self.assertRaises(ValueError): reproduce.verify_inputs(root,'a')

    def test_comparison_checks_integer_values_and_schema(self):
        a=pd.DataFrame({'KRW':[1000000000000]})
        reproduce.compare_frames(a,a.copy())
        with self.assertRaises(ValueError): reproduce.compare_frames(a,a+1)
        a = pd.DataFrame({'KRW':[1000000000000.,np.nan]})
        with self.assertRaises(ValueError): reproduce.compare_frames(a,a+1)
        with self.assertRaises(ValueError): reproduce.compare_frames(a.assign(extra=0),a)

    def test_zero_or_duplicate_forecast_route_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);(root/'inputs').mkdir()
            routes=pd.DataFrame({'date':['2026-01-01','2026-01-08'],'KCCI':[100,101],
                                 'KNEI':[100,101],'KMDI':[100,101]})
            weekly=pd.DataFrame({'series':['SCFI','CCFI'],'observed_date':['2025-12-31']*2,
                                 'provider_registration_date':['2025-12-31']*2,'index_points':[100,100]})
            routes.to_csv(root/'inputs/routes.csv',index=False);weekly.to_csv(root/'inputs/weekly_indices.csv',index=False)
            guards.forecast_inputs(root)
            routes.loc[0,'KNEI']=0;routes.to_csv(root/'inputs/routes.csv',index=False)
            with self.assertRaises(ValueError): guards.forecast_inputs(root)
            routes.loc[0,'KNEI']=100;routes.loc[1,'date']=routes.loc[0,'date']
            routes.to_csv(root/'inputs/routes.csv',index=False)
            with self.assertRaises(ValueError): guards.forecast_inputs(root)


if __name__ == '__main__':
    unittest.main()
