"""
C KCCI·PortWatch 입력 대사와 운임·통항 특징 생성
- 실행: pipeline.py가 불러 사용 (c-preprocess 단계)
- 입력: _local/work/regime/inputs/ (kcci_original.xls, kcci_canonical.csv, portwatch_canonical.csv, portwatch_raw_records.csv)
- 결과: kcci_original_table.csv, portwatch_daily_audit.csv, data_audit.json (같은 inputs 폴더)
- 주의: KCCI 원 XLS·정리본, PortWatch 원 기록·정리본이 한 칸이라도 다르면 중단,
        통항 7일 평균은 KCCI 발표 전날까지 7일이 모두 있을 때만 계산 (부분 평균 없음)
"""
from pathlib import Path
import csv,json,hashlib,math
import numpy as np
import pandas as pd
from analysis.c_external.runner.runtime import area_root

# ============================ [설정] ============================
# 세 전처리 파일에 같은 블록이 있음 (INP는 미사용)
ROOT=area_root("regime")
OUT=ROOT/"inputs"
INP=OUT
MAX_AGE=14
# ===============================================================


def csv(frame,name):
    """inputs 폴더에 CSV 저장 (위의 csv 모듈과 이름만 같음, 모듈은 쓰지 않음)"""
    frame.to_csv(OUT/name,index=False,encoding="utf-8-sig")


def js(path,obj):
    """JSON 저장"""
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=str),encoding="utf8")


# KCCI 13개 노선 지수
ROUTES = ['KUWI','KUEI','KNEI','KMDI','KMEI','KAUI','KLEI','KLWI','KSAI','KWAI','KCI','KJI','KSEI']


# PortWatch 항로 지점 ID → 항로 이름
PORTS = {'chokepoint1':'suez','chokepoint2':'panama','chokepoint4':'bab','chokepoint7':'cape'}


def audit_inputs(folder):
    """KCCI 원 XLS·정리본과 PortWatch 원 기록·정리본 대사, 항로별 결측 점검표 (불일치 시 중단)"""
    # 1. KCCI 원 XLS와 정리본의 날짜·노선별 값 대조
    original = pd.read_excel(folder/'kcci_original.xls',header=1)
    original['date'] = pd.to_datetime(original['DATE'].astype(str),format='%Y%m%d')
    k = original[['date','KCCI']+ROUTES].sort_values('date').reset_index(drop=True)
    canonical = pd.read_csv(folder/'kcci_canonical.csv',parse_dates=['date'])
    cmp = k.merge(canonical,on='date',suffixes=('_original','_canonical'),how='outer',indicator=True)
    value_mismatches = sum(int((cmp[c+'_original']!=cmp[c+'_canonical']).sum()) for c in ['KCCI']+ROUTES)
    assert len(k)==201 and len(ROUTES)==13 and not k.date.duplicated().any()
    assert value_mismatches==0 and cmp['_merge'].eq('both').all(), 'Original KCCI reconciliation failed'
    csv(k,'kcci_original_table.csv')

    # 2. PortWatch 원 기록의 중복·충돌 확인과 정리본 대조
    d = pd.read_csv(folder/'portwatch_canonical.csv',parse_dates=['date'])
    r = pd.read_csv(folder/'portwatch_raw_records.csv',parse_dates=['date'])
    assert not d.duplicated(['date','portid']).any()
    conflicts = r.groupby(['date','portid']).n_container.nunique(dropna=False)
    assert not (conflicts>1).any(), 'Conflicting raw acquisitions require manual adjudication'
    raw = r.drop_duplicates(['date','portid'])
    cmpd = d[['date','portid','n_container']].merge(raw[['date','portid','n_container']],on=['date','portid'],how='outer',suffixes=('_canonical','_raw'),indicator=True)
    bad = (~cmpd['_merge'].eq('both')) | (~np.isclose(cmpd.n_container_canonical,cmpd.n_container_raw,equal_nan=True))
    assert not bad.any(), 'Raw PortWatch values do not reconcile'

    # 3. 항로별 날짜 결측·0값 점검표
    audit = []
    for pid,name in PORTS.items():
        s = d[d.portid==pid].set_index('date').sort_index()
        full = pd.date_range(d.date.min(),d.date.max(),freq='D')
        values = s.n_container.reindex(full)
        audit.append(dict(portid=pid,route=name,expected_days=len(full),observed_days=len(s),
                          calendar_missing=int((~full.isin(s.index)).sum()),value_missing=int(s.n_container.isna().sum()),
                          total_missing=int(values.isna().sum()),missing_rate=float(values.isna().mean()),
                          valid_zeros=int(values.eq(0).sum()),first_date=str(s.index.min().date()),
                          last_date=str(s.index.max().date()),raw_records=int(r.portid.eq(pid).sum()),
                          raw_unique_days=int(raw.portid.eq(pid).sum()),raw_value_mismatch=0,
                          snapshot_at=str(s.snapshot_at.max()),availability_basis='snapshot_upper_bound_not_historical_release'))
    csv(pd.DataFrame(audit),'portwatch_daily_audit.csv')

    # 4. 전체 대사 결과 기록
    details = dict(kcci_releases=len(k),kcci_routes=len(ROUTES),kcci_cells_checked=len(k)*14,
                   kcci_mismatches=value_mismatches,kcci_first=str(k.date.min().date()),kcci_last=str(k.date.max().date()),
                   release_gap_days=k.date.diff().dt.days.value_counts().sort_index().to_dict(),
                   raw_portwatch_records=len(r),canonical_portwatch_rows=len(d),raw_conflicting_keys=0,
                   raw_unsupported_keys=int(bad.sum()),portwatch=audit,
                   temporal_status='retrospective; historical public availability unverified',
                   monthly_status='supplementary only; unknown monthly statistic and original publication timestamp')
    js(OUT/'data_audit.json',details)
    return k,d,details


def weekly_flows(k,d):
    """KCCI 발표일마다 직전 7일 항로별 통항 평균 (7일이 모두 있을 때만, 부분 평균 없음)"""
    rows=[]
    for date in k.date:
        # numpy 시간 간격 변환 문제를 피하기 위한 datetime.date 계산
        from datetime import timedelta
        origin=date.to_pydatetime().date()
        dates=pd.date_range(origin-timedelta(days=7),origin-timedelta(days=1),freq='D')
        row=dict(date=date,observation_start=dates[0],observation_end=dates[-1])
        for pid,name in PORTS.items():
            part=d[d.portid==pid].set_index('date').reindex(dates)
            valid=part.n_container.notna()
            row[name+'_observed_days']=int(valid.sum())
            row[name+'_missing_rate']=float(1-valid.mean())
            row[name+'_mean']=float(part.n_container.mean()) if valid.all() else np.nan
            observed_snap=part.snapshot_at.dropna()
            row[name+'_snapshot_at']=str(observed_snap.max()) if len(observed_snap) else None
            row[name+'_historical_available']=False
        rows.append(row)
    frame=pd.DataFrame(rows)
    assert (frame.observation_end<frame.date).all()
    return frame


def build_features(k,d):
    """KCCI 운임 특징(수준·변화·변동성·노선 구성)과 통항 특징, 기간 구분"""
    # 1. KCCI 수준·4발표 변화·8발표 변동성
    f=k[['date','KCCI']].copy()
    dev=k.date.between('2023-01-01','2025-12-31')
    log=np.log(k.KCCI.astype(float))
    f['log_kcci']=log
    f['change_1_release']=log.diff()
    f['change_4_release']=log.diff(4)
    f['volatility_8_release']=log.diff().rolling(8,min_periods=8).std(ddof=1)

    # 2. 노선 구성 특징 (유럽 상대 수준, 개발기간 중앙값 기준 노선 간 퍼짐, 상승 노선 비율)
    f['europe_relative']=np.log(k[['KNEI','KMDI']]).mean(axis=1)-np.log(k[['KUWI','KUEI']]).mean(axis=1)
    normalization=k.loc[dev,ROUTES].median()
    f['route_dispersion']=np.log(k[ROUTES].div(normalization)).std(axis=1,ddof=1)
    f['route_breadth_4_release']=np.log(k[ROUTES]).diff(4).gt(0).mean(axis=1).where(k.index>=4)

    # 3. 통항 특징 (희망봉/수에즈 비율, 파나마·바브엘만데브 4발표 변화)
    flow=weekly_flows(k,d)
    f=f.merge(flow,on='date',validate='one_to_one')
    f['cape_suez_log_ratio']=np.log1p(f.cape_mean)-np.log1p(f.suez_mean)
    f['panama_change_4_release']=np.log1p(f.panama_mean).diff(4)
    f['bab_change_4_release']=np.log1p(f.bab_mean).diff(4)

    # 4. 기간 구분(2022 준비·2023~2025 개발·2026 설명)과 해석 범위 표시
    f['split']=np.select([f.date.dt.year.between(2023,2025),f.date.dt.year.eq(2026)],['development','2026_description'],default='warmup_2022')
    f['snapshot_availability_verified']=False
    f['release_clock_assumption']='date origin; KCCI scheduled 14:00 KST not individual historical timestamp verified'
    f['scope']='retrospective_explanation_only'
    return f,normalization
