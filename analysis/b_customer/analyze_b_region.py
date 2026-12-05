"""
B 트랙 분석 ③: 수출 목적지 지역 비중·국가 집중도
- 준비: pip install pandas matplotlib (anaconda 기본 포함)
- output/trade_hs_country_month.csv, country_region_map.csv가 있는 상태에서 그냥 실행
- 결과: output/figures/ 그림 3개 + output/b_region_summary.csv
"""
import sys
from pathlib import Path

# ============================ [설정] ============================
BASE_DIR = Path(__file__).resolve().parent
TRADE_CSV = BASE_DIR / "output" / "trade_hs_country_month.csv"
MAP_CSV = BASE_DIR / "country_region_map.csv"
FIG_DIR = BASE_DIR / "output" / "figures"
SUMMARY_CSV = BASE_DIR / "output" / "b_region_summary.csv"
START, END = "2020Q1", "2026Q3"      # 분석 분기 (3개월 다 찬 분기까지)
FOCUS_Q, BASE_Q = "2026Q2", "2025Q2"  # 물량 변화 분해를 볼 분기와 비교 분기
TOP_N = 6                             # 그림에 따로 그릴 지역 수 (나머지는 '그 외')
# ===============================================================

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    import pandas as pd
except ImportError:
    print("먼저 설치하세요: pip install pandas matplotlib")
    if sys.stdin.isatty():
        input("엔터를 누르면 종료합니다...")
    sys.exit(1)

C1 = "#2a78d6"
INK, INK2, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
SOURCE = "자료: 관세청 품목별 국가별 수출입실적 (HS 390110·390120·390210), 수출 순중량 기준. 지역 분류는 country_region_map.csv"


def set_korean_font():
    """한글 글꼴 지정 (윈도우: 맑은 고딕)"""
    for name in ["Malgun Gothic", "AppleGothic", "NanumGothic", "Noto Sans CJK KR"]:
        if any(f.name == name for f in font_manager.fontManager.ttflist):
            plt.rcParams["font.family"] = name
            break
    plt.rcParams["axes.unicode_minus"] = False


def style(ax, title, ylabel=""):
    """공통 스타일: 얇은 격자, 위·오른쪽 테두리 제거"""
    ax.set_facecolor(SURFACE)
    ax.set_title(title, loc="left", fontsize=11, color=INK, pad=8)
    ax.set_ylabel(ylabel, color=INK2, fontsize=9)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=8)


def load() -> pd.DataFrame:
    """수출 행만 읽고 지역·분기·연도 붙이기"""
    d = pd.read_csv(TRADE_CSV, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    d = d[d["import_export"] == "export"].copy()
    d["w"] = pd.to_numeric(d["net_weight_kg"]) / 1000  # 톤
    m = pd.read_csv(MAP_CSV, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    d = d.merge(m[["partner_country", "region", "tw_sales_region"]], on="partner_country", how="left")
    d["region"] = d["region"].fillna("미분류")
    d["quarter"] = pd.PeriodIndex(d["year_month"], freq="M").asfreq("Q").astype(str)
    d["year"] = d["year_month"].str[:4]
    return d


def region_share(d: pd.DataFrame, by: str) -> pd.DataFrame:
    """기간(by)별 지역 수출 중량 비중 (행=기간, 열=지역)"""
    w = d.groupby([by, "region"])["w"].sum().unstack(fill_value=0)
    return w.div(w.sum(axis=1), axis=0)


def concentration(d: pd.DataFrame, by: str) -> pd.DataFrame:
    """기간별 국가 HHI, 상위 3개국 비중, 중국 비중"""
    w = d.groupby([by, "partner_country"])["w"].sum()
    s = w / w.groupby(level=by).transform("sum")
    out = pd.DataFrame({"hhi": (s ** 2).groupby(level=by).sum(),
                        "top3_share": s.groupby(level=by).nlargest(3).groupby(level=0).sum()})
    out["china_share"] = s.xs("CN", level="partner_country")
    return out


def fig_region_share(share: pd.DataFrame, top: list, path: Path):
    """지역별 비중 추이: 지역마다 칸을 나눈 작은 그림 (축 하나씩)"""
    cols = top + ["그 외"]
    data = share[top].copy()
    data["그 외"] = 1 - data.sum(axis=1)
    fig, axes = plt.subplots(2, 4, figsize=(13, 6), facecolor=SURFACE)
    x = range(len(data))
    for ax, c in zip(axes.flat, cols):
        y = data[c] * 100
        ax.plot(x, y, color=C1, linewidth=2)
        ax.annotate(f"{y.iloc[-1]:.1f}%", (len(y) - 1, y.iloc[-1]), textcoords="offset points",
                    xytext=(0, 6), ha="right", fontsize=8, color=INK)
        style(ax, c, "%")
        ax.set_xticks([i for i, q in enumerate(data.index) if q.endswith("Q1")])
        ax.set_xticklabels([q[:4] for q in data.index if q.endswith("Q1")], fontsize=7)
    axes.flat[-1].axis("off")
    fig.suptitle("목적지 지역별 수출 중량 비중 (분기)", x=0.01, ha="left", fontsize=13, color=INK)
    fig.text(0.01, 0.01, SOURCE, fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def fig_concentration(conc: pd.DataFrame, path: Path):
    """국가 집중도: HHI / 상위 3개국 비중 / 중국 비중 (3단, 축 따로)"""
    panels = [("hhi", "국가 집중도 HHI (중량 비중²의 합)", ""),
              ("top3_share", "상위 3개국 비중", "%"), ("china_share", "중국 비중", "%")]
    fig, axes = plt.subplots(3, 1, figsize=(11, 7.5), sharex=True, facecolor=SURFACE)
    x = range(len(conc))
    for ax, (col, title, unit) in zip(axes, panels):
        y = conc[col] * (100 if unit == "%" else 1)
        ax.plot(x, y, color=C1, linewidth=2, marker="o", markersize=3)
        style(ax, title, unit)
    axes[-1].set_xticks([i for i, q in enumerate(conc.index) if q.endswith("Q1")])
    axes[-1].set_xticklabels([q for q in conc.index if q.endswith("Q1")])
    fig.text(0.01, 0.005, SOURCE, fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def focus_change(d: pd.DataFrame) -> pd.DataFrame:
    """FOCUS_Q vs BASE_Q 지역별 수출 중량 변화(톤)와 전체 변화에서 차지하는 몫"""
    w = d[d["quarter"].isin([FOCUS_Q, BASE_Q])].groupby(["region", "quarter"])["w"].sum().unstack(fill_value=0)
    w["change_ton"] = w[FOCUS_Q] - w[BASE_Q]
    w["change_pct"] = (w[FOCUS_Q] / w[BASE_Q] - 1) * 100
    w["share_of_total_change"] = w["change_ton"] / w["change_ton"].sum()
    return w.sort_values("change_ton")


def fig_focus_change(ch: pd.DataFrame, path: Path):
    """특정 분기 물량 변화가 어느 지역에서 났는지 (가로 막대, 천 톤)"""
    fig, ax = plt.subplots(figsize=(10, 5.5), facecolor=SURFACE)
    y = range(len(ch))
    vals = ch["change_ton"] / 1000
    ax.barh(y, vals, color=C1, height=0.6)
    ax.axvline(0, color=INK2, linewidth=0.8)
    ax.set_yticks(list(y))
    ax.set_yticklabels(ch.index)
    for i, v in enumerate(vals):
        ax.text(v + (1 if v >= 0 else -1), i, f"{v:+.0f}", va="center",
                ha="left" if v >= 0 else "right", fontsize=8, color=INK)
    style(ax, f"{FOCUS_Q} 수출 중량 변화의 지역별 분해 ({BASE_Q} 대비)", "")
    ax.set_xlabel("천 톤", color=INK2, fontsize=9)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.grid(axis="y", visible=False)
    fig.text(0.01, 0.01, SOURCE, fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def main():
    """읽기 → 분기 지역비중·집중도 → 그림 3개 → 연도별 요약표 저장"""
    for p in [TRADE_CSV, MAP_CSV]:
        if not p.exists():
            print(f"파일이 없습니다: {p}")
            return
    set_korean_font()
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    d = load()
    dq = d[(d["quarter"] >= START) & (d["quarter"] <= END)]
    share_q = region_share(dq, "quarter")
    conc_q = concentration(dq, "quarter")
    top = share_q.mean().sort_values(ascending=False).head(TOP_N).index.tolist()

    fig_region_share(share_q, top, FIG_DIR / "b4_region_share.png")
    fig_concentration(conc_q, FIG_DIR / "b5_concentration.png")
    ch = focus_change(d)
    fig_focus_change(ch, FIG_DIR / "b6_focus_quarter_change.png")

    # 연도별 요약 (2026은 1~9월)
    dy = dq.copy()
    dy["period"] = dy["year"].where(dy["year"] != "2026", "2026(1~9월)")
    share_y = region_share(dy, "period")
    conc_y = concentration(dy, "period")
    tw_y = dy[dy["tw_sales_region"] != ""].groupby("period")["w"].sum() / dy.groupby("period")["w"].sum()
    summary = (share_y.add_prefix("share_").join(conc_y).assign(tw_sales_region_share=tw_y)
               .reset_index().rename(columns={"index": "period"}))
    summary.to_csv(SUMMARY_CSV, index=False, encoding="utf-8-sig")
    ch.reset_index().to_csv(SUMMARY_CSV.with_name("b_region_focus_change.csv"), index=False, encoding="utf-8-sig")

    print(f"[완료] 그림 3개: {FIG_DIR}")
    print(f"[완료] 요약표: {SUMMARY_CSV}, b_region_focus_change.csv\n")
    show = summary.set_index("period")[[f"share_{r}" for r in top] + ["hhi", "top3_share", "tw_sales_region_share"]]
    print((show * 100).round(1).to_string())
    print(f"\n{FOCUS_Q} vs {BASE_Q} 지역별 중량 변화(천 톤):")
    print((ch["change_ton"] / 1000).round(1).to_string())


if __name__ == "__main__":
    try:
        main()
    finally:
        if sys.stdin.isatty():  # 직접 실행한 창에서만 멈춤 (자동 실행 시 바로 종료)
            input("\n엔터를 누르면 종료합니다...")
