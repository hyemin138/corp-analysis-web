"""
B 트랙 분석 ②·④: 물량·단가 분해, HS별 단가, 마진 대조
- 준비: pip install pandas matplotlib (anaconda에는 기본 포함)
- output/b_quarterly_trade_margin.csv가 있는 상태에서 그냥 실행
- 결과: output/figures/ 그림 3개 + output/b_analysis_summary.csv
"""
import sys
from pathlib import Path

# ============================ [설정] ============================
BASE_DIR = Path(__file__).resolve().parent
QUARTERLY_CSV = BASE_DIR / "output" / "b_quarterly_trade_margin.csv"
FIG_DIR = BASE_DIR / "output" / "figures"
SUMMARY_CSV = BASE_DIR / "output" / "b_analysis_summary.csv"
# ===============================================================

try:
    import matplotlib
    matplotlib.use("Agg")  # 창 없이 파일로만 저장
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    import pandas as pd
except ImportError:
    print("먼저 설치하세요: pip install pandas matplotlib")
    if sys.stdin.isatty():
        input("엔터를 누르면 종료합니다...")
    sys.exit(1)

# 색: 범주 1~3번 고정 순서 (파랑, 주황, 청록), 글자는 회색 계열
C1, C2, C3 = "#2a78d6", "#eb6834", "#1baf7a"
INK, INK2, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
HS_LABEL = {"390110": "PE(비중<0.94)", "390120": "PE(비중≥0.94)", "390210": "PP"}


def set_korean_font():
    """설치된 한글 글꼴을 찾아 지정 (윈도우: 맑은 고딕)"""
    for name in ["Malgun Gothic", "AppleGothic", "NanumGothic", "Noto Sans CJK KR"]:
        if any(f.name == name for f in font_manager.fontManager.ttflist):
            plt.rcParams["font.family"] = name
            break
    plt.rcParams["axes.unicode_minus"] = False  # 마이너스 기호 깨짐 방지


def style(ax, title, ylabel):
    """공통 스타일: 얇은 회색 격자, 위·오른쪽 테두리 제거"""
    ax.set_facecolor(SURFACE)
    ax.set_title(title, loc="left", fontsize=12, color=INK, pad=28 if ylabel != "%" else 10)
    ax.set_ylabel(ylabel, color=INK2, fontsize=9)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=8)


def xticks(ax, quarters):
    """x축: 분기 라벨을 Q1마다만 표시"""
    ax.set_xticks(range(len(quarters)))
    ax.set_xticklabels([q if q.endswith("Q1") else "" for q in quarters], rotation=0)


def fig_decomposition(q: pd.DataFrame, path: Path):
    """② 전년 동분기 대비 수출금액 변화 = 물량 몫 + 단가 몫 (로그 차이×100)"""
    d = q.dropna(subset=["dln_value"])
    x = range(len(d))
    w, p, v = d["dln_weight"] * 100, d["dln_price"] * 100, d["dln_value"] * 100
    fig, ax = plt.subplots(figsize=(11, 4.6), facecolor=SURFACE)
    # 양수끼리·음수끼리 쌓기 (부호가 다른 막대도 겹치지 않게)
    pos_w, neg_w = w.clip(lower=0), w.clip(upper=0)
    pos_p, neg_p = p.clip(lower=0), p.clip(upper=0)
    ax.bar(x, pos_w, color=C1, width=0.7, label="물량 효과 (중량)", edgecolor=SURFACE, linewidth=1)
    ax.bar(x, neg_w, color=C1, width=0.7, edgecolor=SURFACE, linewidth=1)
    ax.bar(x, pos_p, bottom=pos_w, color=C2, width=0.7, label="단가 효과 (USD/kg)", edgecolor=SURFACE, linewidth=1)
    ax.bar(x, neg_p, bottom=neg_w, color=C2, width=0.7, edgecolor=SURFACE, linewidth=1)
    ax.plot(x, v, color=INK, linewidth=2, marker="o", markersize=4, label="금액 변화 (합계)")
    ax.axhline(0, color=INK2, linewidth=0.8)
    style(ax, "석유화학 3품목 수출금액 변화의 분해 (전년 동분기 대비)", "로그 변화 ×100 (≈%)")
    xticks(ax, d["quarter"].tolist())
    ax.legend(frameon=False, fontsize=9, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3)
    fig.text(0.01, 0.01, "자료: 관세청 품목별 국가별 수출입실적 (HS 390110·390120·390210). 금액 변화 = 물량 효과 + 단가 효과",
             fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def fig_unit_price(q: pd.DataFrame, path: Path):
    """HS별 분기 수출단가 추이 (끝점에 품목명 직접 표기)"""
    fig, ax = plt.subplots(figsize=(11, 4.6), facecolor=SURFACE)
    x = list(range(len(q)))
    ends = []
    for code, color in zip(["390110", "390120", "390210"], [C1, C2, C3]):
        y = q[f"unit_price_{code}"]
        ax.plot(x, y, color=color, linewidth=2, label=HS_LABEL[code])
        ends.append([y.iloc[-1], HS_LABEL[code]])
    ends.sort()                                   # 끝점 라벨이 겹치지 않게 간격 확보
    gap = (ax.get_ylim()[1] - ax.get_ylim()[0]) * 0.05
    for i in range(1, len(ends)):
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + gap)
    for yv, name in ends:
        ax.text(x[-1] + 0.3, yv, name, color=INK, fontsize=8, va="center")
    style(ax, "품목별 수출단가 추이 (분기)", "USD/kg")
    xticks(ax, q["quarter"].tolist())
    ax.set_xlim(-0.5, len(q) + 2.5)
    ax.legend(frameon=False, fontsize=9, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3)
    fig.text(0.01, 0.01, "자료: 관세청 품목별 국가별 수출입실적. 단가 = 수출금액 ÷ 순중량(중량 0인 행 제외). 운임·물류 단가가 아님",
             fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def fig_margin_compare(m: pd.DataFrame, path: Path):
    """④ 같은 분기의 종합물류 마진·수출 중량 YoY·단가 YoY (축을 나눈 3단 그림)"""
    panels = [("tw_gl_gross_margin_pct", "태웅 종합물류 매출총이익률", "%"),
              ("export_weight_ton_yoy_pct", "수출 중량 전년 동분기 대비", "%"),
              ("unit_price_usd_per_kg_yoy_pct", "수출 단가 전년 동분기 대비", "%")]
    fig, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True, facecolor=SURFACE)
    x = range(len(m))
    for ax, (col, title, unit) in zip(axes, panels):
        y = m[col]
        if col == "tw_gl_gross_margin_pct":
            ax.plot(x, y, color=C1, linewidth=2, marker="o", markersize=5)
            for i in [y.idxmax(), y.idxmin()]:  # 최고·최저만 값 표시
                ax.annotate(f"{y[i]:.2f}%", (m.index.get_loc(i), y[i]), textcoords="offset points",
                            xytext=(0, 7), ha="center", fontsize=8, color=INK)
        else:
            ax.bar(x, y, color=C1, width=0.6)
            ax.axhline(0, color=INK2, linewidth=0.8)
        style(ax, title, unit)
    axes[-1].set_xticks(list(x))
    axes[-1].set_xticklabels(m["quarter"], rotation=45, ha="right")
    fig.text(0.01, 0.005, "자료: 태웅로직스 정기보고서(매출원가 등 표, 단일분기 복원), 관세청 수출입실적. 15개 분기 — 동시 관찰이며 인과 아님",
             fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(path, dpi=200)
    plt.close(fig)


def summarize(q: pd.DataFrame, m: pd.DataFrame) -> pd.DataFrame:
    """요약표: 연도별 분해 평균 + 마진과 시장지표의 상관(참고용, n=15)"""
    rows = []
    d = q.dropna(subset=["dln_value"]).copy()
    d["year"] = d["quarter"].str[:4]
    for y, g in d.groupby("year"):
        rows.append({"section": "분해_연평균(로그×100)", "item": y,
                     "value_change": g["dln_value"].mean() * 100,
                     "weight_effect": g["dln_weight"].mean() * 100,
                     "price_effect": g["dln_price"].mean() * 100, "n": len(g)})
    targets = {"export_weight_ton_yoy_pct": "수출 중량 YoY",
               "unit_price_usd_per_kg_yoy_pct": "수출 단가 YoY",
               "export_value_usd_yoy_pct": "수출 금액 YoY",
               "hhi_country_weight": "국가 집중도 HHI"}
    for col, name in targets.items():
        rows.append({"section": "마진과의_상관(같은 분기, 참고용)", "item": name,
                     "pearson": m["tw_gl_gross_margin_pct"].corr(m[col]),
                     "spearman": m["tw_gl_gross_margin_pct"].corr(m[col], method="spearman"),
                     "n": int(m[[col, "tw_gl_gross_margin_pct"]].dropna().shape[0])})
    return pd.DataFrame(rows)


def main():
    """분기표 읽기 → 그림 3개 저장 → 요약표 저장"""
    if not QUARTERLY_CSV.exists():
        print(f"파일이 없습니다: {QUARTERLY_CSV}  (build_b_quarterly.py 먼저 실행)")
        return
    set_korean_font()
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    q = pd.read_csv(QUARTERLY_CSV, encoding="utf-8-sig")
    m = q[q["margin_available"] == True].reset_index(drop=True)  # 마진 있는 15분기

    fig_decomposition(q, FIG_DIR / "b1_value_decomposition.png")
    fig_unit_price(q, FIG_DIR / "b2_unit_price_by_hs.png")
    fig_margin_compare(m, FIG_DIR / "b3_margin_vs_market.png")
    s = summarize(q, m)
    s.to_csv(SUMMARY_CSV, index=False, encoding="utf-8-sig")

    print(f"[완료] 그림 3개: {FIG_DIR}")
    print(f"[완료] 요약표: {SUMMARY_CSV}\n")
    print(s.round(3).to_string(index=False))


if __name__ == "__main__":
    try:
        main()
    finally:
        if sys.stdin.isatty():  # 직접 실행한 창에서만 멈춤 (자동 실행 시 바로 종료)
            input("\n엔터를 누르면 종료합니다...")
