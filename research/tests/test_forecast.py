import unittest
import numpy as np
import pandas as pd


class ForecastTests(unittest.TestCase):
    def test_maturity_and_interval_future_label_exclusion(self):
        from analysis.c_external.forecast.forecast_models import mature, interval
        origin = pd.Timestamp('2026-03-01')
        d = pd.DataFrame({'features_complete':[True]*3,'date':pd.to_datetime(['2026-01-01']*3),
                          'target_date':pd.to_datetime(['2026-02-28','2026-03-01','2026-03-02'])})
        self.assertEqual(mature(d,origin).tolist(), [True,False,False])
        history = [{'origin':pd.Timestamp('2025-01-01'), 'target_date':origin,
                    'actual_y':1000.,'prediction':0.}]
        half,n,_ = interval(history,origin)
        self.assertEqual(n,0); self.assertTrue(np.isnan(half))

    def test_scaler_is_fit_only_on_supplied_training_rows(self):
        from analysis.c_external.forecast.forecast_models import ridge_fit_predict
        _, meta = ridge_fit_predict([[1.,3.],[3.,3.]], [1.,2.], [100000.,3.])
        self.assertEqual(meta['mean'], [2.,3.])
        self.assertEqual(meta['scale'], [1.,1.])

    def test_forecast_holm_family(self):
        from analysis.c_external.forecast.analyze_forecasts import holm
        self.assertTrue(np.allclose(holm(np.array([.03,.01,.2])), [.06,.03,.2]))


if __name__ == '__main__':
    unittest.main()
