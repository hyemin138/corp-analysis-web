"""
관세청 품목별 국가별 수출입실적 수집
- 준비: pip install requests pandas
- 아래 [설정] 확인 후 그냥 실행
- 결과: 이 파일 옆에 trade_hs_country_month.csv 저장
- 인증키: 환경변수 DATA_GO_KR_KEY에 넣고 실행 (파일에 직접 쓰지 않음)
"""
# ============================ [설정] ============================
import os
SERVICE_KEY = os.environ.get("DATA_GO_KR_KEY", "")  # 공공데이터포털 인증키

START = "201901"   # 시작년월
END = "202612"     # 종료년월 (아직 안 온 달은 자동 제외)

HS_CODES = ["390110", "390120", "390210"]  # 받을 HS코드
COUNTRIES = []     # 국가코드 (비우면 전체 국가)

OUT_FILE = "trade_hs_country_month.csv"
# ===============================================================

import os
import sys
import time
import xml.etree.ElementTree as ET
from datetime import date
from urllib.parse import unquote

try:
    import pandas as pd
    import requests
except ImportError:
    print("먼저 설치하세요: pip install requests pandas")
    if sys.stdin.isatty():
        input("엔터를 누르면 종료합니다...")
    sys.exit(1)

URL = "https://apis.data.go.kr/1220000/nitemtrade/getNitemtradeList"


def month_chunks(start: str, end: str):
    """조회기간 1년 제한 → 12개월 단위로 나눔 (미래 달 제외)"""
    s = pd.Period(start, freq="M")
    e = min(pd.Period(end, freq="M"), pd.Period(date.today(), freq="M"))
    while s <= e:
        chunk_end = min(s + 11, e)
        yield s.strftime("%Y%m"), chunk_end.strftime("%Y%m")
        s = chunk_end + 1


def fetch(start, end, hs=None, country=None, retries=3):
    """API 1회 호출 → item 목록 반환 (네트워크 오류는 재시도, 인증·API 오류는 즉시 중단)"""
    key = unquote(SERVICE_KEY) if "%" in SERVICE_KEY else SERVICE_KEY  # 인코딩 키도 허용
    params = {"serviceKey": key, "strtYymm": start, "endYymm": end}
    if hs:
        params["hsSgn"] = hs
    if country:
        params["cntyCd"] = country

    last_err = None
    for attempt in range(1, retries + 1):
        try:
            r = requests.get(URL, params=params, timeout=60)
            if r.status_code == 403:
                raise RuntimeError("403 거절 — 인증키가 틀렸거나, 이 API 활용신청 승인/반영 전입니다.")
            r.raise_for_status()
            break
        except RuntimeError:
            raise
        except requests.RequestException as ex:
            last_err = ex
            time.sleep(2 * attempt)
    else:
        raise RuntimeError(f"네트워크 오류: {last_err}")

    text = r.text.strip()
    if not text.startswith("<"):
        raise RuntimeError(f"XML이 아닌 응답: {text[:300]}")
    root = ET.fromstring(text)

    auth_err = root.find(".//returnAuthMsg")
    if auth_err is not None:
        raise RuntimeError(f"인증 오류 [{root.findtext('.//returnReasonCode')}] {auth_err.text}")
    code = root.findtext(".//resultCode")
    if code and code not in ("00", "0", "000"):
        raise RuntimeError(f"API 오류 [{code}] {root.findtext('.//resultMsg')}")

    return [{c.tag: (c.text or "").strip() for c in item} for item in root.iter("item") if len(item)]


def to_numeric_cols(df):
    """코드·이름·연월 열은 문자 유지, 나머지 숫자 열만 숫자로 변환"""
    keep_str = {"hsCd", "hsCode", "statCd", "statCdCntnKor1", "statKor", "year"}
    for c in df.columns:
        if c in keep_str or df[c].dtype != object:
            continue
        conv = pd.to_numeric(df[c].str.replace(",", ""), errors="coerce")
        if conv.notna().sum() == df[c].replace("", pd.NA).notna().sum():  # 전부 숫자일 때만
            df[c] = conv
    return df


def main():
    """HS × 국가 × 12개월 구간별 호출 → 합쳐서 CSV 저장 → 실패 구간 출력"""
    if not SERVICE_KEY.strip():
        print("환경변수 DATA_GO_KR_KEY에 인증키를 넣고 다시 실행하세요.")
        return

    os.chdir(os.path.dirname(os.path.abspath(__file__)))  # 결과를 이 파일 옆에 저장
    hs_list = HS_CODES or [None]
    cn_list = COUNTRIES or [None]
    chunks = list(month_chunks(START, END))
    total = len(hs_list) * len(cn_list) * len(chunks)

    all_rows, failed, n = [], [], 0
    for hs in hs_list:
        for cn in cn_list:
            for s, e in chunks:
                n += 1
                label = f"[{n}/{total}] {s}~{e} HS={hs or '-'} 국가={cn or '-'}"
                try:
                    rows = fetch(s, e, hs, cn)
                    all_rows.extend(rows)
                    print(f"{label} → {len(rows)}건")
                except RuntimeError as ex:
                    print(f"{label} → 실패: {ex}")
                    failed.append(label)
                    if "403" in str(ex) or "인증" in str(ex):
                        print("인증 문제라 중단합니다.")
                        return
                time.sleep(0.3)  # 호출 간격

    if not all_rows:
        print("받은 데이터가 없습니다.")
        return

    df = to_numeric_cols(pd.DataFrame(all_rows)).drop_duplicates()
    df.to_csv(OUT_FILE, index=False, encoding="utf-8-sig")  # 엑셀 한글 깨짐 방지
    print(f"\n저장 완료: {os.path.abspath(OUT_FILE)}  ({len(df)}행)")
    print(f"컬럼: {list(df.columns)}")
    if failed:
        print(f"\n실패한 구간 {len(failed)}개:")
        for f in failed:
            print("  ", f)


if __name__ == "__main__":
    try:
        main()
    finally:
        if sys.stdin.isatty():  # 직접 실행한 창에서만 멈춤 (자동 실행 시 바로 종료)
            input("\n엔터를 누르면 종료합니다...")
