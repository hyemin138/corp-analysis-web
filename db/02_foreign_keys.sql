-- 02. 외래키 (테이블 생성 후 적용)
-- 출처: Supabase 프로젝트 company-dashboard 의 public 스키마를 2026-12-12 카탈로그 조회로 내보냄
-- 데이터(행)는 포함하지 않는다. 실행 순서: 01 → 02 → 03 → 04 → 05

alter table public.accounting_bridges add constraint accounting_bridges_company_id_from_period_fkey FOREIGN KEY (company_id, from_period) REFERENCES financial_statements(company_id, period);
alter table public.accounting_bridges add constraint accounting_bridges_company_id_to_period_fkey FOREIGN KEY (company_id, to_period) REFERENCES financial_statements(company_id, period);
alter table public.calendar_months add constraint calendar_months_quarter_fkey FOREIGN KEY (quarter) REFERENCES calendar_quarters(quarter);
alter table public.evidence_register add constraint evidence_register_company_id_fkey FOREIGN KEY (company_id) REFERENCES companies(company_id);
alter table public.financial_statements add constraint financial_statements_company_id_fkey FOREIGN KEY (company_id) REFERENCES companies(company_id);
alter table public.financial_statements add constraint financial_statements_period_fkey FOREIGN KEY (period) REFERENCES fiscal_periods(period);
alter table public.forecast_features add constraint forecast_features_date_fkey FOREIGN KEY (date) REFERENCES market_dates(date);
alter table public.forecast_metrics add constraint forecast_metrics_model_id_model_version_fkey FOREIGN KEY (model_id, model_version) REFERENCES forecast_models(model_id, model_version);
alter table public.forecast_metrics add constraint forecast_metrics_target_fkey FOREIGN KEY (target) REFERENCES forecast_targets(target);
alter table public.forecast_predictions add constraint forecast_predictions_model_id_model_version_fkey FOREIGN KEY (model_id, model_version) REFERENCES forecast_models(model_id, model_version);
alter table public.forecast_predictions add constraint forecast_predictions_origin_fkey FOREIGN KEY (origin) REFERENCES forecast_features(date);
alter table public.forecast_predictions add constraint forecast_predictions_target_fkey FOREIGN KEY (target) REFERENCES forecast_targets(target);
alter table public.freight_observations add constraint freight_observations_date_fkey FOREIGN KEY (date) REFERENCES market_dates(date);
alter table public.freight_observations add constraint freight_observations_series_fkey FOREIGN KEY (series) REFERENCES freight_series(series);
alter table public.gross_profit_decomposition add constraint gross_profit_decomposition_company_id_period_fkey FOREIGN KEY (company_id, period) REFERENCES financial_statements(company_id, period);
alter table public.market_features_weekly add constraint market_features_weekly_date_fkey FOREIGN KEY (date) REFERENCES market_dates(date);
alter table public.peer_cost_comparison add constraint peer_cost_comparison_company_id_period_fkey FOREIGN KEY (company_id, period) REFERENCES financial_statements(company_id, period);
alter table public.portwatch_daily add constraint portwatch_daily_portid_fkey FOREIGN KEY (portid) REFERENCES ports(portid);
alter table public.product_region_quarter add constraint product_region_quarter_quarter_fkey FOREIGN KEY (quarter) REFERENCES calendar_quarters(quarter);
alter table public.profiles add constraint profiles_fk_users FOREIGN KEY (id) REFERENCES auth.users(id) ON DELETE CASCADE;
alter table public.quarterly_trade_margin add constraint quarterly_trade_margin_quarter_fkey FOREIGN KEY (quarter) REFERENCES calendar_quarters(quarter);
alter table public.regime_labels add constraint regime_labels_date_fkey FOREIGN KEY (date) REFERENCES market_features_weekly(date);
alter table public.regime_labels add constraint regime_labels_run_id_fkey FOREIGN KEY (run_id) REFERENCES regime_runs(run_id);
alter table public.regime_labels add constraint regime_labels_transition_id_fkey FOREIGN KEY (transition_id) REFERENCES regime_transitions(index);
alter table public.segment_margin_quarterly add constraint segment_margin_quarterly_company_id_fkey FOREIGN KEY (company_id) REFERENCES companies(company_id);
alter table public.segment_margin_quarterly add constraint segment_margin_quarterly_quarter_fkey FOREIGN KEY (quarter) REFERENCES calendar_quarters(quarter);
alter table public.segment_profitability add constraint segment_profitability_company_id_fkey FOREIGN KEY (company_id) REFERENCES companies(company_id);
alter table public.segment_profitability add constraint segment_profitability_period_fkey FOREIGN KEY (period) REFERENCES fiscal_periods(period);
alter table public.trade_monthly add constraint trade_monthly_hs_code_hs_revision_fkey FOREIGN KEY (hs_code, hs_revision) REFERENCES products(hs_code, hs_revision);
alter table public.trade_monthly add constraint trade_monthly_partner_country_fkey FOREIGN KEY (partner_country) REFERENCES countries(partner_country);
alter table public.trade_monthly add constraint trade_monthly_year_month_fkey FOREIGN KEY (year_month) REFERENCES calendar_months(year_month);
alter table public.working_capital_metrics add constraint working_capital_metrics_company_id_fkey FOREIGN KEY (company_id) REFERENCES companies(company_id);
alter table public.working_capital_metrics add constraint working_capital_metrics_period_fkey FOREIGN KEY (period) REFERENCES fiscal_periods(period);
