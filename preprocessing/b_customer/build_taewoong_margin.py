"""
태웅로직스 종합물류 단일분기 매출총이익률 복원
- 준비: pip install pdfplumber pandas
- 이 파일 옆 'dart_pdfs' 폴더에 DART 보고서 PDF를 넣고 그냥 실행
- 결과: 같은 폴더에 CSV 저장
"""
import re
import sys
from pathlib import Path

# ===== 설정 =====
BASE_DIR = Path(__file__).resolve().parent
PDF_DIR = BASE_DIR / "dart_pdfs"
OUT_CSV = BASE_DIR / "taewoong_general_logistics_margin_quarterly.csv"
START_QUARTER = "2023Q1"
END_QUARTER = "2026Q3"
PAUSE_AT_END = True  # 실행 후 창이 바로 닫히지 않게
# ================

try:
    import pandas as pd
    import pdfplumber
except ImportError:
    print("먼저 설치하세요: pip install pdfplumber pandas")
    if sys.stdin.isatty():
        input("엔터를 누르면 종료합니다...")
    sys.exit(1)

SECTION = "II. 사업의 내용 > 주요 제품 등 > 주요품목 매출원가 등"
NUM = r"\(?-?[\d,]+\)?"
END_DATE_RE = re.compile(r"(\d{4})\s*[.년]\s*(\d{1,2})\s*[.월]\s*(\d{1,2})\s*일?\s*까지")
ROW_RE = re.compile(rf"종합물류\s+({NUM})\s+({NUM})\s+[\d.]+%")
FILED_RE = re.compile(r"(\d{4}\.\d{2}\.\d{2})")
REPORT_NAME = {3: "분기보고서", 6: "반기보고서", 9: "분기보고서", 12: "사업보고서"}
CUM_LABEL = {3: "Q1", 6: "H1", 9: "Q3", 12: "FY"}


def to_int(s: str) -> int:
    """'1,234' → 1234, '(1,234)'·'-1,234' → -1234"""
    s = s.replace(",", "")
    neg = s.startswith("(") or s.startswith("-")
    v = int(s.strip("()-"))
    return -v if neg else v


def read_report(path: Path) -> dict:
    """PDF 1개에서 보고 기간, 정정 여부, 종합물류 누적 매출·매출원가를 읽음"""
    with pdfplumber.open(path) as pdf:
        # 표지의 '사업연도 ~ 까지' 날짜로 기간 판정
        head = "\n".join((p.extract_text() or "") for p in pdf.pages[:12])
        m = END_DATE_RE.search(head)
        if not m:
            raise ValueError("표지에서 사업연도 종료일을 찾지 못함")
        year, month = int(m.group(1)), int(m.group(2))
        corrected = "정 정 신 고" in head or "정정신고" in head

        # '매출원가 등' 표의 종합물류 행: [당기 누적, 전년, 전전년]
        rows, page_no = None, None
        for i, page in enumerate(pdf.pages):
            text = page.extract_text() or ""
            if "원가율" not in text or "매출원가" not in text:
                continue
            found = ROW_RE.findall(text[text.index("원가율"):])
            if found:
                rows = [(to_int(a), to_int(b)) for a, b in found[:3]]
                page_no = i + 1
                break
        if rows is None:
            raise ValueError("'매출원가 등' 표의 종합물류 행을 찾지 못함")

    filed = FILED_RE.search(path.name)
    return {
        "file": path.name, "year": year, "month": month, "cum": CUM_LABEL[month],
        "corrected": corrected,
        "report": ("[기재정정] " if corrected else "") + f"{REPORT_NAME[month]} ({year}.{month:02d})",
        "filed": filed.group(1) if filed else "", "page": page_no,
        "cum_revenue": rows[0][0], "cum_cogs": rows[0][1],
        "prior_fy": rows[1] if len(rows) > 1 else None,
        "prior2_fy": rows[2] if len(rows) > 2 else None,
    }


def pick_reports(reports: list) -> dict:
    """같은 기간 보고서가 여러 개면 정정본 → 늦은 제출본 우선"""
    chosen = {}
    for r in sorted(reports, key=lambda r: (r["corrected"], r["filed"])):
        key = (r["year"], r["cum"])
        if key in chosen:
            print(f"[알림] {r['year']} {r['cum']} 중복: {chosen[key]['file']} → {r['file']} 사용")
        chosen[key] = r
    return chosen


def cross_check(reports: list, chosen: dict):
    """각 보고서의 전년·전전년 연간 행이 사업보고서 연간값과 같은지 확인"""
    issues = []
    fy = {y: (r["cum_revenue"], r["cum_cogs"]) for (y, c), r in chosen.items() if c == "FY"}
    for r in reports:
        for k, val in [(1, r["prior_fy"]), (2, r["prior2_fy"])]:
            if val is None:
                continue
            y = r["year"] - k
            fy.setdefault(y, val)  # 사업보고서 없는 연도는 이 값으로 채움
            if fy[y] != val:
                issues.append(f"{y}년 연간값 불일치: {r['file']} {val} vs 기준 {fy[y]}")
    return issues, fy


def build_quarters(chosen: dict, fy: dict) -> pd.DataFrame:
    """누적값 차감으로 단일분기 계산 (Q2=반기−Q1, Q3=3분기−반기, Q4=연간−3분기)"""
    out = []
    for y in sorted({y for y, _ in chosen}):
        prev = None
        for qi, c in enumerate(["Q1", "H1", "Q3", "FY"], start=1):
            r = chosen.get((y, c))
            if r is None and c == "FY" and y in fy:  # 사업보고서 대신 다음 보고서의 전년 행
                r = {"cum_revenue": fy[y][0], "cum_cogs": fy[y][1],
                     "report": f"(다음 보고서의 전년 행) {y}년 연간", "filed": "", "page": ""}
            if r is None:
                prev = None
                continue
            if c != "Q1" and prev is None:
                print(f"[경고] {y} {c}: 직전 누적 보고서가 없어 계산 불가")
                continue
            rev = r["cum_revenue"] - (prev["cum_revenue"] if prev else 0)
            cogs = r["cum_cogs"] - (prev["cum_cogs"] if prev else 0)
            gp = rev - cogs
            out.append({
                "quarter": f"{y}Q{qi}", "segment": "종합물류", "basis": "단일분기(누적 차감)",
                "cum_revenue_krw_thousand": r["cum_revenue"],
                "cum_cogs_krw_thousand": r["cum_cogs"],
                "prev_cum_revenue_krw_thousand": prev["cum_revenue"] if prev else "",
                "prev_cum_cogs_krw_thousand": prev["cum_cogs"] if prev else "",
                "revenue_krw_thousand": rev, "cogs_krw_thousand": cogs,
                "gross_profit_krw_thousand": gp,
                "gross_margin_pct": f"{gp / rev * 100:.2f}",  # 금액 차감 후 비율 계산
                "source_report": r["report"], "source_filing_date": r["filed"],
                "source_page": r["page"],
                "prev_source_report": prev["report"] if prev else "",
                "source_section": SECTION,
            })
            prev = r
    return pd.DataFrame(out)


def main():
    """PDF 읽기 → 기간별 선택 → 연간값 검증 → 단일분기 계산 → CSV 저장"""
    if not PDF_DIR.exists():
        print(f"PDF 폴더가 없습니다: {PDF_DIR}")
        return
    pdfs = sorted(PDF_DIR.glob("*.pdf"))
    print(f"PDF {len(pdfs)}개 읽는 중... (몇 분 걸릴 수 있음)\n")

    reports = []
    for p in pdfs:
        try:
            r = read_report(p)
            reports.append(r)
            print(f"[읽음] {p.name}: {r['report']} 누적 매출 {r['cum_revenue']:,} (p.{r['page']})")
        except Exception as e:
            print(f"[건너뜀] {p.name}: {e}")
    if not reports:
        print("읽은 보고서가 없습니다.")
        return

    chosen = pick_reports(reports)
    issues, fy = cross_check(reports, chosen)
    for msg in issues:
        print("[불일치]", msg)

    df = build_quarters(chosen, fy)
    df = df[(df["quarter"] >= START_QUARTER) & (df["quarter"] <= END_QUARTER)]
    df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")  # 엑셀 한글 깨짐 방지
    print(f"\n[완료] {OUT_CSV} ({len(df)}개 분기)")
    print(df[["quarter", "revenue_krw_thousand", "gross_margin_pct"]].to_string(index=False))


if __name__ == "__main__":
    main()
    if PAUSE_AT_END and sys.stdin.isatty():  # 직접 실행한 창에서만 멈춤
        input("\n엔터를 누르면 종료합니다...")
