"""
국가 → 지역 매핑표 만들기 (B 트랙 ③ 국가 집중도·지역 분석용)
- 준비: pip install pandas
- output/trade_hs_country_month.csv가 있는 상태에서 그냥 실행
- 결과: country_region_map.csv (국가코드별 분석 지역 / KCCI 노선 / 태웅 매출지역)
- 분류 기준을 바꾸려면 아래 REGIONS, KCCI_ROUTE, TW_REGION만 고치면 됨
"""
import sys
from pathlib import Path

# ============================ [설정] ============================
BASE_DIR = Path(__file__).resolve().parent
TRADE_CSV = BASE_DIR / "output" / "trade_hs_country_month.csv"
OUT_CSV = BASE_DIR / "country_region_map.csv"
# ===============================================================

try:
    import pandas as pd
except ImportError:
    print("먼저 설치하세요: pip install pandas")
    if sys.stdin.isatty():
        input("엔터를 누르면 종료합니다...")
    sys.exit(1)

# 분석 지역: 국가코드(ISO 2자리) 목록
REGIONS = {
    "중국": ["CN"],
    "동북아(중국 제외)": ["JP", "TW", "HK", "MO", "MN"],
    "동남아": ["VN", "TH", "ID", "MY", "PH", "SG", "MM", "KH", "LA", "BN"],
    "남아시아": ["IN", "BD", "PK", "LK", "NP", "AF"],
    "중동": ["SA", "AE", "QA", "OM", "KW", "BH", "IQ", "IR", "IL", "JO", "LB", "SY", "YE"],
    "지중해·북아프리카": ["TR", "IT", "ES", "PT", "GR", "MT", "CY", "HR", "SI", "AL", "ME",
                   "EG", "DZ", "MA", "TN", "LY"],
    "북서유럽": ["BE", "NL", "DE", "FR", "GB", "IE", "DK", "SE", "FI", "NO", "IS", "LU", "CH", "AT"],
    "중동부유럽": ["PL", "CZ", "SK", "HU", "RO", "BG", "LT", "LV", "EE", "RS", "MK"],
    "CIS": ["RU", "UA", "BY", "UZ", "KZ", "TM", "TJ", "KG", "AZ", "GE", "AM"],
    "북미": ["US", "CA", "PR", "GU", "MP", "AS"],
    "중남미": ["MX", "PE", "CL", "CO", "BR", "EC", "GT", "AR", "SV", "DO", "CR", "UY", "PY",
            "PA", "VE", "HN", "NI", "HT", "GY", "SR", "TT", "JM", "BO", "CW", "AN", "BB",
            "VC", "AI", "DM", "CU"],
    "사하라이남 아프리카": ["NG", "GH", "CI", "KE", "ZA", "TZ", "AO", "TG", "CD", "MZ", "CM", "SN",
                    "ET", "DJ", "MG", "CG", "SL", "GN", "ZM", "SD", "LR", "BJ", "MR", "ZW",
                    "MU", "GA", "NA", "MW", "UG", "GM", "RE", "CV", "RW", "GW", "SO", "KM", "SZ", "CF"],
    "오세아니아": ["AU", "NZ", "FJ", "PF", "PG", "WS", "CC"],
    "기타": ["GS", "ZZ"],  # 남조지아, 기타국
}

# KCCI 노선 대응 (부산발 13개 노선 기준, 노선 구성은 KOBC 자료로 확인 필요)
# 명확히 대응되는 국가만 넣고, 나머지는 빈칸(해당 노선 없음 또는 판단 보류)
KCCI_ROUTE = {
    "중국": ["CN"],
    "일본": ["JP"],
    "동남아": REGIONS["동남아"],
    "중동": ["SA", "AE", "QA", "OM", "KW", "BH", "IQ"],
    "북유럽": REGIONS["북서유럽"] + ["PL", "LT", "LV", "EE"],
    "지중해": ["TR", "IT", "ES", "PT", "GR", "MT", "CY", "HR", "SI", "EG", "DZ", "MA", "TN", "LY"],
    "미주(서안·동안 구분 불가)": ["US", "CA"],
    "남미동안": ["BR", "AR", "UY", "PY"],
    "남미서안": ["PE", "CL", "EC"],
    "서아프리카": ["NG", "GH", "CI", "TG", "CM", "SN", "BJ", "LR", "SL", "GN", "GM", "GW", "CV", "MR"],
    "남아프리카": ["ZA", "NA"],
    "호주": ["AU", "NZ"],
}

# 태웅 공시상 매출 지역(남미, CIS지역, 유럽, 아프리카, 중동)과의 대응
TW_REGION = {
    "남미": ["중남미"],
    "CIS": ["CIS"],
    "유럽": ["북서유럽", "중동부유럽", "지중해·북아프리카"],
    "아프리카": ["사하라이남 아프리카"],
    "중동": ["중동"],
}


def invert(mapping: dict) -> dict:
    """{그룹: [코드...]} → {코드: 그룹}"""
    return {code: group for group, codes in mapping.items() for code in codes}


def main():
    """데이터의 국가 목록 읽기 → 지역·노선·태웅지역 붙이기 → 미분류 확인 → 저장"""
    if not TRADE_CSV.exists():
        print(f"파일이 없습니다: {TRADE_CSV}  (clean_trade_b.py 먼저 실행)")
        return

    d = pd.read_csv(TRADE_CSV, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    d["w"] = pd.to_numeric(d["net_weight_kg"])
    exp_w = d[d["import_export"] == "export"].groupby("partner_country")["w"].sum()
    countries = (d[["partner_country", "partner_country_name"]]
                 .drop_duplicates("partner_country").sort_values("partner_country"))

    region = invert(REGIONS)
    route = invert(KCCI_ROUTE)
    tw = {r: tw_name for tw_name, regs in TW_REGION.items() for r in regs}

    countries["region"] = countries["partner_country"].map(region).fillna("미분류")
    countries["kcci_route"] = countries["partner_country"].map(route).fillna("")
    countries["tw_sales_region"] = countries["region"].map(tw).fillna("")
    countries["export_weight_share_2019_2026"] = (
        countries["partner_country"].map(exp_w).fillna(0) / exp_w.sum()).round(5)

    countries = countries.sort_values("export_weight_share_2019_2026", ascending=False)
    countries.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

    print(f"[완료] {OUT_CSV} ({len(countries)}개국)")
    un = countries[countries["region"] == "미분류"]
    print(f"미분류 {len(un)}개국: {', '.join(un['partner_country'] + ':' + un['partner_country_name']) or '없음'}")
    print("\n지역별 수출 중량 비중(2019~2026 합계):")
    print(countries.groupby("region")["export_weight_share_2019_2026"].sum()
          .sort_values(ascending=False).map("{:.1%}".format).to_string())
    print(f"\nKCCI 노선 대응 국가 비중: {countries.loc[countries['kcci_route'] != '', 'export_weight_share_2019_2026'].sum():.1%}")


if __name__ == "__main__":
    try:
        main()
    finally:
        if sys.stdin.isatty():  # 직접 실행한 창에서만 멈춤 (자동 실행 시 바로 종료)
            input("\n엔터를 누르면 종료합니다...")
