"""
B 트랙 최종 분기 CSV: 석유화학 수출(분기 합산) + 태웅 종합물류 마진
- 준비: pip install pandas
- 먼저 clean_trade_b.py 실행 (output/trade_hs_country_month.csv 생성)
- 마진 CSV를 이 파일 옆에 두고 그냥 실행
- 결과: output/b_quarterly_trade_margin.csv
"""
import sys
from pathlib import Path

# ============================ [설정] ============================
BASE_DIR = Path(__file__).resolve().parent
TRADE_CSV = BASE_DIR / "output" / "trade_hs_country_month.csv"          # 정제본
MARGIN_CSV = BASE_DIR / "taewoong_general_logistics_margin_quarterly.csv"
OUT_CSV = BASE_DIR / "output" / "b_quarterly_trade_margin.csv"
START_QUARTER = "2020Q1"   # 분석 시작 (2019는 YoY 기준으로만 사용)
# ===============================================================

try:
    import pandas as pd
except ImportError:
    print("먼저 설치하세요: pip install pandas")
    if sys.stdin.isatty():
        input("엔터를 누르면 종료합니다...")
    sys.exit(1)


def load_exports(path: Path) -> pd.DataFrame:
    """정제본에서 수출 행만 읽고 분기 열 추가"""
    df = pd.read_csv(path, dtype={"hs_code": str, "hs6": str, "partner_country": str},
                     keep_default_na=False, encoding="utf-8-sig")
    df = df[df["import_export"] == "export"].copy()
    for c in ["value_usd", "net_weight_kg"]:
        df[c] = pd.to_numeric(df[c])
    df["quarter"] = pd.PeriodIndex(df["year_month"], freq="M").asfreq("Q").astype(str)
    return df


def quarter_totals(df: pd.DataFrame) -> pd.DataFrame:
    """분기별 전체·HS6별 수출 중량(톤)·금액(USD)·단가(USD/kg)"""
    priced = df[df["net_weight_kg"] > 0]   # 단가는 중량 있는 행만으로 계산

    tot = df.groupby("quarter").agg(n_months=("year_month", "nunique"),
                                    export_value_usd=("value_usd", "sum"),
                                    export_weight_ton=("net_weight_kg", lambda s: s.sum() / 1000))
    p = priced.groupby("quarter")[["value_usd", "net_weight_kg"]].sum()
    tot["unit_price_usd_per_kg"] = p["value_usd"] / p["net_weight_kg"]

    # HS6별: 390110 / 390120 / 390210
    hs = df.groupby(["quarter", "hs6"])[["value_usd", "net_weight_kg"]].sum()
    hs_p = priced.groupby(["quarter", "hs6"])[["value_usd", "net_weight_kg"]].sum()
    hs_wide = pd.DataFrame(index=tot.index)
    for code in sorted(df["hs6"].unique()):
        sub = hs.xs(code, level="hs6")
        sub_p = hs_p.xs(code, level="hs6")
        hs_wide[f"weight_ton_{code}"] = sub["net_weight_kg"] / 1000
        hs_wide[f"value_usd_{code}"] = sub["value_usd"]
        hs_wide[f"unit_price_{code}"] = sub_p["value_usd"] / sub_p["net_weight_kg"]
        hs_wide[f"weight_share_{code}"] = sub["net_weight_kg"] / (tot["export_weight_ton"] * 1000)
    return tot.join(hs_wide)


def concentration(df: pd.DataFrame) -> pd.DataFrame:
    """분기별 국가 집중도: HHI(중량 비중²의 합), 상위 3개국 비중·이름"""
    w = df.groupby(["quarter", "partner_country"])["net_weight_kg"].sum()
    share = w / w.groupby(level="quarter").transform("sum")
    out = pd.DataFrame({"hhi_country_weight": (share ** 2).groupby(level="quarter").sum()})
    top = share.sort_values(ascending=False).groupby(level="quarter").head(3)
    out["top3_share"] = top.groupby(level="quarter").sum()
    out["top3_countries"] = top.reset_index().groupby("quarter")["partner_country"].apply("/".join)
    return out


def add_yoy(q: pd.DataFrame) -> pd.DataFrame:
    """전년 동분기 대비 변화율(%)과 로그 분해 (Δln금액 = Δln중량 + Δln단가)"""
    import numpy as np
    q = q.sort_index()
    for c in ["export_weight_ton", "export_value_usd", "unit_price_usd_per_kg"]:
        q[f"{c}_yoy_pct"] = (q[c] / q[c].shift(4) - 1) * 100
    q["dln_value"] = np.log(q["export_value_usd"]).diff(4)
    q["dln_weight"] = np.log(q["export_weight_ton"]).diff(4)
    q["dln_price"] = np.log(q["unit_price_usd_per_kg"]).diff(4)
    return q


def load_margin(path: Path) -> pd.DataFrame:
    """종합물류 단일분기 매출·매출총이익·마진만 가져옴"""
    m = pd.read_csv(path, encoding="utf-8-sig")
    m = m[["quarter", "revenue_krw_thousand", "gross_profit_krw_thousand", "gross_margin_pct"]]
    return m.rename(columns={"revenue_krw_thousand": "tw_gl_revenue_krw_thousand",
                             "gross_profit_krw_thousand": "tw_gl_gross_profit_krw_thousand",
                             "gross_margin_pct": "tw_gl_gross_margin_pct"}).set_index("quarter")


def main():
    """수출 분기 합산 → 집중도 → YoY → 마진 결합 → 미완성 분기 제외 → 저장"""
    for p in [TRADE_CSV, MARGIN_CSV]:
        if not p.exists():
            print(f"파일이 없습니다: {p}")
            return

    ex = load_exports(TRADE_CSV)
    q = quarter_totals(ex).join(concentration(ex))
    q = add_yoy(q)                                   # 2019 포함 상태에서 계산
    q = q.join(load_margin(MARGIN_CSV), how="left")
    q["margin_available"] = q["tw_gl_gross_margin_pct"].notna()

    incomplete = q.index[q["n_months"] < 3].tolist()  # 3개월 안 찬 분기 제외
    q = q[(q["n_months"] == 3) & (q.index >= START_QUARTER)]

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    q.reset_index().rename(columns={"index": "quarter"}).to_csv(OUT_CSV, index=False,
                                                                 encoding="utf-8-sig")
    print(f"[완료] {OUT_CSV} ({len(q)}개 분기: {q.index.min()}~{q.index.max()})")
    print(f"마진 있는 분기 {int(q['margin_available'].sum())}개 / 제외한 미완성 분기 {incomplete}")
    print(q[["export_weight_ton", "unit_price_usd_per_kg", "export_weight_ton_yoy_pct",
             "hhi_country_weight", "tw_gl_gross_margin_pct"]].tail(8).round(2).to_string())


if __name__ == "__main__":
    try:
        main()
    finally:
        if sys.stdin.isatty():  # 직접 실행한 창에서만 멈춤 (자동 실행 시 바로 종료)
            input("\n엔터를 누르면 종료합니다...")
