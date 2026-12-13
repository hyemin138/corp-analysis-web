/* 관리자 데이터 관리 대상 테이블 목록
 * 입력: 없음(고정 허용 목록)
 * 출력: 영역별 테이블 이름과 기본키
 * 주의: 이 목록에 없는 테이블은 조회·내보내기·업로드를 모두 거부한다. profiles는 회원 관리 화면에서만 다룬다.
 */

export type DataTable = {
  name: string;
  label: string;
  area: "A" | "B" | "C";
  primaryKey: string[];
};

export const DATA_TABLES: DataTable[] = [
  { name: "companies", label: "비교기업 목록", area: "A", primaryKey: ["company_id"] },
  { name: "fiscal_periods", label: "회계기간", area: "A", primaryKey: ["period"] },
  { name: "financial_statements", label: "재무제표·비율", area: "A", primaryKey: ["company_id", "period"] },
  { name: "accounting_bridges", label: "영업이익 변화 분해", area: "A", primaryKey: ["company_id", "from_period", "to_period"] },
  { name: "gross_profit_decomposition", label: "매출총이익 분해", area: "A", primaryKey: ["company_id", "period", "scope"] },
  { name: "segment_profitability", label: "사업부문 수익성", area: "A", primaryKey: ["company_id", "period", "segment", "scope"] },
  { name: "segment_margin_quarterly", label: "분기 부문 마진", area: "A", primaryKey: ["company_id", "quarter", "segment", "basis"] },
  { name: "working_capital_metrics", label: "운전자본 지표", area: "A", primaryKey: ["company_id", "period", "metric", "scope"] },
  { name: "peer_cost_comparison", label: "비교기업 원가 비교", area: "A", primaryKey: ["company_id", "period"] },
  { name: "source_registry", label: "원자료 출처", area: "A", primaryKey: ["source_id"] },
  { name: "evidence_register", label: "공시 근거 기록", area: "A", primaryKey: ["evidence_id"] },
  { name: "products", label: "HS 품목", area: "B", primaryKey: ["hs_code", "hs_revision"] },
  { name: "countries", label: "상대국·지역", area: "B", primaryKey: ["partner_country"] },
  { name: "calendar_months", label: "월 기준표", area: "B", primaryKey: ["year_month"] },
  { name: "calendar_quarters", label: "분기 기준표", area: "B", primaryKey: ["quarter"] },
  { name: "trade_monthly", label: "월별 수출입", area: "B", primaryKey: ["hs_code", "partner_country", "year_month", "import_export"] },
  { name: "quarterly_trade_margin", label: "분기 수출·마진", area: "B", primaryKey: ["quarter"] },
  { name: "product_region_quarter", label: "품목×지역×분기", area: "B", primaryKey: ["hs6", "region", "quarter"] },
  { name: "region_summary", label: "지역 비중·HHI", area: "B", primaryKey: ["period"] },
  { name: "region_focus_change", label: "지역 변화", area: "B", primaryKey: ["region"] },
  { name: "hypotheses", label: "가설·판정", area: "B", primaryKey: ["id"] },
  { name: "market_dates", label: "KCCI 발표일", area: "C", primaryKey: ["date"] },
  { name: "freight_series", label: "운임 지수 목록", area: "C", primaryKey: ["series"] },
  { name: "freight_observations", label: "운임 지수 관측", area: "C", primaryKey: ["series", "date"] },
  { name: "ports", label: "해협·항만", area: "C", primaryKey: ["portid"] },
  { name: "portwatch_daily", label: "일별 통항", area: "C", primaryKey: ["portid", "date"] },
  { name: "market_features_weekly", label: "주간 시장 특징량", area: "C", primaryKey: ["date"] },
  { name: "regime_labels", label: "시장 상태 라벨", area: "C", primaryKey: ["date"] },
  { name: "regime_runs", label: "상태 연속구간", area: "C", primaryKey: ["run_id"] },
  { name: "regime_transitions", label: "상태 전환", area: "C", primaryKey: ["index"] },
  { name: "correlation_tests", label: "상관 검정", area: "C", primaryKey: ["indicator"] },
  { name: "forecast_models", label: "예측 모델", area: "C", primaryKey: ["model_id", "model_version"] },
  { name: "forecast_targets", label: "예측 대상", area: "C", primaryKey: ["target"] },
  { name: "forecast_features", label: "예측 입력", area: "C", primaryKey: ["date"] },
  { name: "forecast_predictions", label: "예측 결과", area: "C", primaryKey: ["model_id", "model_version", "target", "origin"] },
  { name: "forecast_metrics", label: "예측 성능", area: "C", primaryKey: ["model_id", "model_version", "target", "phase"] },
];

// 허용 목록에서 테이블 정의를 찾는다. 없으면 null을 돌려준다.
export function findDataTable(name: string | null | undefined): DataTable | null {
  return DATA_TABLES.find((table) => table.name === name) ?? null;
}
