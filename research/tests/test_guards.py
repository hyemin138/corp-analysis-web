import hashlib
import json
import os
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
        mixed=pd.DataFrame({'mixed':[1000000000000.,.25]})
        changed=mixed.copy();changed.loc[0,'mixed']+=1.5
        with self.assertRaises(ValueError): reproduce.compare_frames(changed,mixed)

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

    def test_cross_stage_values_are_exact_and_date_order_is_irrelevant(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)/'forecast';regime=Path(temp)/'regime/inputs'
            (root/'inputs').mkdir(parents=True);regime.mkdir(parents=True)
            routes=pd.DataFrame({'date':['2026-01-01','2026-01-08'],'KCCI':[4000.,4001.],
                                 'KNEI':[4000.,4001.],'KMDI':[4000.,4001.]})
            weekly=pd.DataFrame({'series':['SCFI','CCFI'],'observed_date':['2025-12-31']*2,
                                 'provider_registration_date':['2025-12-31']*2,'index_points':[2000.,2000.]})
            routes.to_csv(root/'inputs/routes.csv',index=False)
            weekly.to_csv(root/'inputs/weekly_indices.csv',index=False)
            routes.iloc[::-1].to_csv(regime/'kcci_canonical.csv',index=False)
            weekly.iloc[::-1].to_csv(regime/'weekly_indices.csv',index=False)
            guards.forecast_inputs(root)
            altered=routes.copy();altered.loc[0,'KCCI']+=.03
            altered.to_csv(regime/'kcci_canonical.csv',index=False)
            with self.assertRaises(AssertionError): guards.forecast_inputs(root)
            routes.to_csv(regime/'kcci_canonical.csv',index=False)
            weekly.loc[0,'index_points']+=.01
            weekly.to_csv(regime/'weekly_indices.csv',index=False)
            with self.assertRaises(AssertionError): guards.forecast_inputs(root)

    def test_partial_lock_rejected_and_new_package_lock_not_original(self):
        with tempfile.TemporaryDirectory() as temp:
            work=Path(temp);root=work/'forecast';audit=root/'audit';audit.mkdir(parents=True)
            amendment=audit/'implementation_amendment.json';lock=audit/'design_lock.json'
            amendment.write_text('{}')
            with self.assertRaises(ValueError): guards.forecast_lock(root)
            amendment.unlink();lock.write_text('{"code_hash":"old-original"}')
            with self.assertRaises(ValueError): guards.forecast_lock(root)
            model=Path(guards.__file__).parent.parent/'analysis/c_external/forecast/forecast_models.py'
            lock.write_text(json.dumps({'code_hash':hashlib.sha256(model.read_bytes()).hexdigest()}))
            self.assertEqual(guards.forecast_lock(root),'NEW_LOCAL_LOCK')
            spec={'inputs':[{'area':'c','path':'forecast/inputs/unused.txt','sha256':'0'*64,'lock_only':True,'generated_by':None}]}
            with patch.object(reproduce,'specification',return_value=spec):
                result=reproduce.verify_inputs(work,'c')
                self.assertEqual(result[0]['status'],'SKIPPED_NO_ORIGINAL_LOCK')

    def test_delivered_phase_skips_generated_files_and_failure_replaces_pass(self):
        with tempfile.TemporaryDirectory() as temp:
            work=Path(temp);p=work/'delivered.txt';p.write_text('fixture')
            spec={'inputs':[{'area':'a','path':'delivered.txt','sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'generated_by':None},
                            {'area':'a','path':'not_yet_generated.txt','sha256':'0'*64,'generated_by':'synthetic'}]}
            with patch.object(reproduce,'specification',return_value=spec):
                self.assertEqual(len(reproduce.verify_inputs(work,'a','delivered')),1)
                report=work/'input_verification_a_generated.json';report.write_text('{"status":"PASS"}')
                with self.assertRaises(ValueError): reproduce.verify_inputs(work,'a','generated')
                self.assertEqual(json.loads(report.read_text())['status'],'FAIL')

    def test_compare_and_validate_exceptions_replace_old_pass_reports(self):
        with tempfile.TemporaryDirectory() as temp:
            work=Path(temp);report=work/'comparison_a.json';report.write_text('{"status":"PASS"}')
            spec={'comparisons':[{'area':'a','output':'missing.csv','reference_sha256':'0'*64}]}
            with patch.object(reproduce,'specification',return_value=spec):
                with self.assertRaises(ValueError): reproduce.compare(work,work/'reference','a')
            self.assertEqual(json.loads(report.read_text())['status'],'FAIL')
            from research import validate
            report=work/'validation_a.json';report.write_text('{"status":"PASS"}')
            with patch.dict(os.environ,{'TAEWOONG_WORKDIR':str(work)}):
                with self.assertRaises(FileNotFoundError): validate.main('a')
            self.assertEqual(json.loads(report.read_text())['status'],'FAIL')

    def test_empty_market_window_checks_rejected(self):
        frame=pd.DataFrame(columns=['check','max_abs_error','passed'])
        with self.assertRaises(ValueError): guards.window_checks(frame)


if __name__ == '__main__':
    unittest.main()
