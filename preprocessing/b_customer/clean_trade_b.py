"""
B 트랙 관세청 HS×국가×월 데이터 정제
- 준비: pip install pandas
- 아래 [설정] 확인 후 그냥 실행 (원본 CSV는 수정하지 않음)
- 결과: output/trade_hs_country_month.csv (설계서 부록 A 기준), output/trade_qa_report.json
"""
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

# ============================ [설정] ============================
BASE_DIR = Path(__file__).resolve().parent
INPUT_CSV = BASE_DIR / "trade_hs_country_month.csv"   # customs_trade.py로 받은 원본
OUT_DIR = BASE_DIR / "output"
DOWNLOADED_AT = "2026-11-23"  # 관세청 API 수집일 (원본 파일 생성 시각 2026-11-23 13:15 기준). 비우면 파일 수정일 사용
PROVIDER_REVISION = "unknown"  # 제공처 자료 기준일·버전 (모르면 unknown)
SOURCE_URL = "https://www.data.go.kr/data/15100475/openapi.do"
# ===============================================================

try:
    import pandas as pd
except ImportError:
    print("먼저 설치하세요: pip install pandas")
    if sys.stdin.isatty():
        input("엔터를 누르면 종료합니다...")
    sys.exit(1)

RAW_COLS = ["balPayments", "expDlr", "expWgt", "hsCd", "impDlr", "impWgt",
            "statCd", "statCdCntnKor1", "statKor", "year"]
NUM_COLS = ["balPayments", "expDlr", "expWgt", "impDlr", "impWgt"]
HS6_NAME = {"390110": "폴리에틸렌(비중 0.94 미만)",
            "390120": "폴리에틸렌(비중 0.94 이상)",
            "390210": "폴리프로필렌"}
OLD_HS_CODES = {"3901201000", "3901209000"}  # 2022년 개정 전 코드
TOTAL_TOLERANCE = 10  # 총계 검산 허용 오차(반올림)


def sha256(path: Path) -> str:
    """원본 파일의 SHA-256 해시 (원본 동결 증빙용)"""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def hs_revision(year_month: str) -> str:
    """HS 개정판 표기: 2022-01 이후 HS2022, 이전 HS2017"""
    return "HS2022" if year_month >= "2022-01" else "HS2017"


def load_raw(path: Path) -> pd.DataFrame:
    """원본 읽기 ('NA'=나미비아가 결측치로 바뀌지 않게 keep_default_na=False)"""
    df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    missing = [c for c in RAW_COLS if c not in df.columns]
    if missing:
        raise ValueError(f"원본에 없는 열: {missing}")
    for c in NUM_COLS:
        df[c] = pd.to_numeric(df[c].str.replace(",", ""), errors="raise")
    return df


def check_block_totals(df: pd.DataFrame) -> list:
    """API 호출 묶음마다 '총계' 행과 세부 행 합계가 맞는지 검산"""
    df = df.copy()
    df["_block"] = (df["year"] == "총계").cumsum()
    results = []
    for b, g in df.groupby("_block"):
        tot, det = g[g["year"] == "총계"], g[g["year"] != "총계"]
        if tot.empty:
            results.append({"block": int(b), "status": "NO_TOTAL_ROW", "rows": len(det)})
            continue
        diffs = [abs(int(det[c].sum() - tot.iloc[0][c])) for c in NUM_COLS]
        results.append({
            "block": int(b),
            "hs_codes": sorted(det["hsCd"].unique().tolist()),
            "period": f"{det['year'].min()}~{det['year'].max()}",
            "rows": len(det),
            "max_abs_diff": max(diffs),
            "status": "PASS" if max(diffs) <= TOTAL_TOLERANCE else "FAIL",
        })
    return results


def to_panel(df: pd.DataFrame, downloaded_at: str, source_hash: str) -> pd.DataFrame:
    """총계 행 제거 → 열 이름 정리 → 수출/수입을 행으로 분리 → 단가·메타데이터 추가"""
    d = df[df["year"] != "총계"].copy()

    d["year_month"] = d["year"].str.replace(".", "-", regex=False)  # 2019.01 → 2019-01
    bad = d.loc[~d["year_month"].str.fullmatch(r"\d{4}-\d{2}"), "year"].unique()
    if len(bad):
        raise ValueError(f"연월 형식 오류: {bad[:5]}")

    d["hs_code"] = d["hsCd"].str.strip()
    d["hs6"] = d["hs_code"].str[:6]                    # 개정 전후 코드를 6자리로 통일
    d["hs6_name"] = d["hs6"].map(HS6_NAME).fillna("")
    d["partner_country"] = d["statCd"].str.strip()
    d["partner_country_name"] = d["statCdCntnKor1"].str.strip()
    d["hs_desc_raw"] = d["statKor"].str.strip()
    d["hs_revision"] = d["year_month"].map(hs_revision)

    exp = d.assign(import_export="export", value_usd=d["expDlr"], net_weight_kg=d["expWgt"])
    imp = d.assign(import_export="import", value_usd=d["impDlr"], net_weight_kg=d["impWgt"])
    p = pd.concat([exp, imp], ignore_index=True)
    p = p[(p["value_usd"] != 0) | (p["net_weight_kg"] != 0)].copy()  # 실적 없는 행 제외

    p["net_weight_ton"] = p["net_weight_kg"] / 1000
    p["unit_price_valid"] = p["net_weight_kg"] > 0      # 중량 0이면 단가 계산 안 함
    p["unit_price_usd_per_kg"] = (p["value_usd"] / p["net_weight_kg"]).where(p["unit_price_valid"])

    p["downloaded_at"] = downloaded_at
    p["provider_revision"] = PROVIDER_REVISION
    p["source_url"] = SOURCE_URL
    p["source_file"] = INPUT_CSV.name
    p["source_file_sha256"] = source_hash

    cols = ["hs_code", "hs6", "hs6_name", "hs_desc_raw", "hs_revision",
            "partner_country", "partner_country_name", "year_month", "import_export",
            "value_usd", "net_weight_kg", "net_weight_ton",
            "unit_price_usd_per_kg", "unit_price_valid",
            "downloaded_at", "provider_revision", "source_url",
            "source_file", "source_file_sha256"]
    return (p[cols]
            .sort_values(["import_export", "hs_code", "partner_country", "year_month"])
            .reset_index(drop=True))


def qa(raw: pd.DataFrame, panel: pd.DataFrame, blocks: list) -> dict:
    """품질 점검: 누락 월, 중복 키, 나미비아, 구HS코드, 중량0 행, 수지 검산"""
    exp = panel[panel["import_export"] == "export"]
    det = raw[raw["year"] != "총계"]
    months = sorted(panel["year_month"].unique())
    all_months = pd.period_range(months[0], months[-1], freq="M").strftime("%Y-%m").tolist()
    key = ["hs_code", "partner_country", "year_month", "import_export"]
    return {
        "raw_rows": int(len(raw)),
        "raw_total_rows_removed": int((raw["year"] == "총계").sum()),
        "panel_rows": int(len(panel)),
        "panel_rows_export": int(len(exp)),
        "panel_rows_import": int((panel["import_export"] == "import").sum()),
        "period": f"{months[0]}~{months[-1]}",
        "missing_months": sorted(set(all_months) - set(months)),
        "duplicate_keys": int(panel.duplicated(key).sum()),
        "hs_codes": sorted(panel["hs_code"].unique().tolist()),
        "hs6_codes": sorted(panel["hs6"].unique().tolist()),
        "countries": int(panel["partner_country"].nunique()),
        "namibia_NA_rows": int((panel["partner_country"] == "NA").sum()),
        "blank_country_rows": int((panel["partner_country"] == "").sum()),
        "export_zero_weight_positive_value_rows":
            int(((exp["net_weight_kg"] == 0) & (exp["value_usd"] > 0)).sum()),
        "old_hs_code_rows_after_2022":
            int((panel["hs_code"].isin(OLD_HS_CODES) & (panel["year_month"] >= "2022-01")).sum()),
        "balPayments_mismatch_rows":
            int((det["balPayments"] != det["expDlr"] - det["impDlr"]).sum()),
        "block_total_check": blocks,
        "block_total_all_pass": all(b["status"] == "PASS" for b in blocks),
    }


def main():
    """원본 해시 → 읽기 → 총계 검산 → 패널 변환 → QA → 저장"""
    if not INPUT_CSV.exists():
        print(f"원본 파일이 없습니다: {INPUT_CSV}")
        return
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    downloaded_at = DOWNLOADED_AT
    if not downloaded_at:
        downloaded_at = datetime.fromtimestamp(INPUT_CSV.stat().st_mtime).strftime("%Y-%m-%d")
        print(f"[알림] DOWNLOADED_AT 미입력 → 파일 수정일 {downloaded_at} 사용 (실제 수집일과 다르면 설정에 입력)")

    source_hash = sha256(INPUT_CSV)
    raw = load_raw(INPUT_CSV)
    blocks = check_block_totals(raw)
    panel = to_panel(raw, downloaded_at, source_hash)
    report = qa(raw, panel, blocks)
    report.update(source_file=INPUT_CSV.name, source_file_sha256=source_hash,
                  downloaded_at=downloaded_at)

    panel_path = OUT_DIR / "trade_hs_country_month.csv"
    panel.to_csv(panel_path, index=False, encoding="utf-8-sig")
    with open(OUT_DIR / "trade_qa_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"[완료] {panel_path}  ({len(panel):,}행)")
    print(f"기간 {report['period']} / 누락 월 {len(report['missing_months'])}개 / "
          f"중복 키 {report['duplicate_keys']}건 / 국가 {report['countries']}개")
    print(f"총계 행 제거 {report['raw_total_rows_removed']}개 / 총계 검산 "
          f"{'PASS' if report['block_total_all_pass'] else 'FAIL'}")
    print(f"나미비아(NA) {report['namibia_NA_rows']}행 / 개정 후 구HS코드 "
          f"{report['old_hs_code_rows_after_2022']}행 / 중량0·금액>0 수출 "
          f"{report['export_zero_weight_positive_value_rows']}행")


if __name__ == "__main__":
    try:
        main()
    finally:
        if sys.stdin.isatty():  # 직접 실행한 창에서만 멈춤 (자동 실행 시 바로 종료)
            input("\n엔터를 누르면 종료합니다...")
