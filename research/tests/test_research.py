import unittest
import numpy as np
import pandas as pd
from analysis.c_external.regime.engine import label, continuity
from preprocessing.c_external.market_inputs import weekly_flows, PORTS
from preprocessing.c_external.weekly import align, native_features




class MarketTests(unittest.TestCase):
    def test_threshold_equality_is_middle_missing_is_not_low(self):
        d = pd.DataFrame({'KCCI':[1.,2.,3.,np.nan], 'change_4_release':[-1.,0.,1.,np.nan],
                          'volatility_8_release':[1.,2.,3.,np.nan]})
        z = label(d, {'KCCI':[1,3], 'change_4_release':[-1,1], 'volatility_8_release':[1,3]})
        self.assertEqual(z.level_state.tolist(), ['middle','middle','middle','NA'])
        self.assertEqual(z.direction_state.tolist(), ['sideways','sideways','sideways','NA'])

    def test_gap_and_invalid_row_do_not_create_transitions(self):
        d = pd.DataFrame({'date':pd.to_datetime(['2026-01-01','2026-01-08','2026-01-29','2026-02-05']),
                          'primary_eligible':[True,True,True,False],
                          'representative_regime':['low','high','low',None], 'split':['test']*4})
        runs, transitions, _, _ = continuity(d)
        self.assertEqual(len(runs), 3)
        self.assertEqual(len(transitions), 1)
        self.assertEqual(runs.iloc[-1].break_reason, 'gap')

    def test_missing_flow_does_not_become_zero_or_partial_mean(self):
        k = pd.DataFrame({'date':pd.to_datetime(['2026-01-08'])})
        rows = [{'date':date,'portid':pid,'n_container':0.,'snapshot_at':'synthetic'}
                for pid in PORTS for date in pd.date_range('2026-01-01','2026-01-07')]
        d = pd.DataFrame(rows)
        result = weekly_flows(k,d)
        self.assertEqual(result.suez_mean.iloc[0], 0)
        d.loc[0,'n_container'] = np.nan
        self.assertTrue(np.isnan(weekly_flows(k,d).suez_mean.iloc[0]))

    def test_asof_does_not_use_same_day_registered_value(self):
        dates = pd.date_range('2026-01-01',periods=10,freq='7D')
        rows = [{'series':s,'observed_date':date,'index_points':100.+i,'source_file':'synthetic',
                 'source_sha256':'synthetic','value_cell':'B1','date_cell':'C1'}
                for s in ['SCFI','CCFI'] for i,date in enumerate(dates)]
        native = native_features(pd.DataFrame(rows))
        result = align(native,pd.DataFrame({'date':[dates[-1]]}))
        self.assertEqual(result.scfi_observed_date.iloc[0], dates[-2])
        stale = align(native,pd.DataFrame({'date':[dates[-1]+pd.Timedelta(days=15)]}))
        self.assertTrue(np.isnan(stale.scfi_logchg1.iloc[0]))


if __name__ == '__main__':
    unittest.main()
