from pathlib import Path
import csv,json,hashlib,re
from functools import lru_cache
from fractions import Fraction as F
from research.runtime import area_root
ROOT=area_root("a_company")
from research.a_company.preprocessing.finance_tables import tables
RESULT=ROOT/"inputs"
COMPANIES=dict(taewoong="태웅로직스",hansol="한솔로지스틱스",intergis="인터지스",kctc="KCTC")


def number(text):
    if text=="-": return 0
    if not re.fullmatch(r"\(?-?(?:\d{1,3}(?:,\d{3})+|\d+)\)?",text):
        raise ValueError(text)
    return int(text.replace(",","").replace("(","-").replace(")",""))


def row(source,table,pattern):
    hits=[r for r in tables(source)[table] if any(re.match(pattern,c) for c in r[:2])]
    if len(hits)!=1: raise ValueError((source,table,pattern,hits))
    return hits[0]


def save(name,records):
    with (RESULT/f"finance_{name}.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=records[0]);writer.writeheader();writer.writerows(records)


def debt(company,annual):
    ext="fy" if annual else "q3"
    src=f"{company}_{ext}_notes"
    if company=="intergis":
        src=src.replace("notes","cfs")
        vals=row(src,3,"^대손상각비")[1:]
        return [number(v) for v in vals],src+"#3"
    ix={"taewoong":([593,596],[198]),"hansol":([148],[115]),"kctc":([534,537],[220,223])}[company][0 if annual else 1]
    if annual and company=="taewoong":src="taewoong_fy"
    vals=[]
    for i in ix:
        r=row(src,i,"^대손상각비"); vals.extend(number(v)*1000 for v in r[1:])
    return vals,src+"#"+",".join(map(str,ix))


patterns=dict(revenue="^(?:매출액|수익)",cogs="^매출원가",gp="^매출총이익",sga_face="^판매비와관리비",op="^영업이익")


def get_pl(source,ix):
    return {key:list(map(number,row(source,ix,pat)[1:])) for key,pat in patterns.items()}


def financials():
    records=[]
    for co in COMPANIES:
        for ext in ("fy","q3"):
            fy=ext=="fy"
            src=f"{co}_{ext}_cfs";ix=3
            if co=="taewoong" and fy:src="taewoong_fy";ix=108
            accounts=get_pl(src,ix)
            bd,loc=debt(co,fy)
            periods=("FY25","FY24") if fy else ("26Q3","26M9","25Q3","25M9")
            for j,p in enumerate(periods):
                a={k:v[j] for k,v in accounts.items()}
                a["sga_comparable"]=a["gp"]-a["op"]
                a["bad_debt"]=bd[j]
                a["other_sga"]=a["sga_comparable"]-a["bad_debt"]
                assert a["revenue"]-a["cogs"]==a["gp"]
                assert a["sga_face"]+(bd[j] if co=="intergis" else 0)==a["sga_comparable"]
                records.append(dict(company=COMPANIES[co],period=p,**a,
                    gpm_pct=100*a["gp"]/a["revenue"],sga_pct=100*a["sga_comparable"]/a["revenue"],
                    opm_pct=100*a["op"]/a["revenue"],source=src+"#"+str(ix),bad_debt_source=loc,
                    unit="KRW",bad_debt_precision="KRW" if co=="intergis" else "KRW thousand"))
    save("statements",records)
    return {(r["company"],r["period"]):r for r in records}


PAIRS=[("FY24","FY25"),("25Q3","26Q3"),("25M9","26M9")]


def bridges(dataset):
    records=[]
    for co in COMPANIES.values():
        for p,q in PAIRS:
            a,b=dataset[co,p],dataset[co,q]
            r=dict(company=co,prior=p,current=q,unit="KRW (ratios in % or pp)",
                revenue_growth_pct=(b["revenue"]/a["revenue"]-1)*100)
            for k in ("revenue","cogs","gp","sga_comparable","bad_debt","other_sga","op","gpm_pct","sga_pct","opm_pct"):
                r["delta_"+k]=b[k]-a[k]
            r["gp_scale_effect"]=round(a["gp"]/a["revenue"]*r["delta_revenue"])
            r["gp_margin_effect"]=r["delta_gp"]-r["gp_scale_effect"]
            r["bad_debt_op_effect"]=-r["delta_bad_debt"];r["other_sga_op_effect"]=-r["delta_other_sga"]
            assert r["delta_gp"]+r["bad_debt_op_effect"]+r["other_sga_op_effect"]==r["delta_op"]
            records.append(r)
    save("bridges",records);return records


def segments(dataset):
    rec=[]
    fy="taewoong_fy"
    periods={"FY24":(fy,98,1),"FY25":(fy,98,0),"25M9":("taewoong_25q3_business",57,0),
        "26M9":("taewoong_q3_business",57,0),"25H1":("taewoong_25h1_business",57,0),"26H1":("taewoong_h1_business",57,0)}
    segment_names=["종합물류","종속법인","연결조정","사업표 합계"]
    def add(p,seg,rev,cost,gp,source):
        rec.append(dict(period=p,segment=seg,revenue_krw=rev,cogs_krw=cost,gp_krw=gp,source=source))
    for p,(src,idx,col) in periods.items():
        rr=tables(src)[idx]
        for j,seg in enumerate(segment_names):
            vals=[]
            for pos in (1+j,5+j,9+j):
                token=rr[pos][-3+col]
                if token=="(70,6667,134)" and p=="25H1":
                    token=tables(src)[35][5][2]
                vals.append(number(token)*1000)
            assert abs(vals[0]-vals[1]-vals[2])<=1000
            add(p,seg,*vals,f"{src}#{idx}"+(" / #35 corrects comma typo" if p=="25H1" and j==2 else ""))
    for year in ("25","26"):
        for seg in segment_names:
            a,b=[next(r for r in rec if r["period"]==year+x and r["segment"]==seg) for x in ("H1","M9")]
            add(year+"Q3",seg,*[b[k]-a[k] for k in ("revenue_krw","cogs_krw","gp_krw")],b["source"]+" minus "+a["source"])
    for p in ("FY24","FY25","25Q3","26Q3","25M9","26M9","25H1","26H1"):
        if p.endswith("H1"):
            h=get_pl("taewoong_h1_cfs",3);j=3 if p=="25H1" else 1
            vals=[h[k][j] for k in ("revenue","cogs","gp")]
        else:
            vals=[dataset["태웅로직스",p][k] for k in ("revenue","cogs","gp")]
        s=next(r for r in rec if r["period"]==p and r["segment"]=="사업표 합계")
        add(p,"연결손익계산서 차이",*[v-s[k] for v,k in zip(vals,("revenue_krw","cogs_krw","gp_krw"))],"연결손익계산서 − 사업표 합계")
    save("segments",rec)


def expenses():
    rows=[]
    for p,ix in (("FY24",596),("FY25",593)):
        for r in tables("taewoong_fy")[ix][2:]:
            rows.append(dict(period=p,expense=r[-2],krw=number(r[-1])*1000,source=f"taewoong_fy#{ix}"))
    for r in tables("taewoong_q3_notes")[198][2:-1]:
        for p,v in zip(("26Q3","26M9","25Q3","25M9"),r[1:]):
            rows.append(dict(period=p,expense=r[0],krw=number(v)*1000,source="taewoong_q3_notes#198"))
    save("sga_note",rows)


def cash_and_ar():
    rows=[]
    def add(p,k,v,unit,source):rows.append(dict(period=p,metric=k,value=v,unit=unit,source=source))
    for src,ix,ps in [("taewoong_fy",112,["FY25","FY24"]),("taewoong_q3_cfs",7,["26M9","25M9"]),("taewoong_h1_cfs",7,["26H1","25H1"])]:
        for pat in ("영업활동현금흐름","투자활동현금흐름","유형자산의 취득","무형자산의 취득","기말현금및현금성자산"):
            vals=row(src,ix,"^"+pat)
            for p,v in zip(ps,vals[1:]):add(p,pat,number(v),"KRW",f"{src}#{ix}")
    for y in ("25","26"):
        for r in list(rows):
            if r["period"]!=y+"M9" or r["metric"]=="기말현금및현금성자산":continue
            h=next(a for a in rows if a["period"]==y+"H1" and a["metric"]==r["metric"])
            add(y+"Q3",r["metric"],r["value"]-h["value"],"KRW",r["source"]+" minus "+h["source"])
    for p,src,ix in [("FY24","taewoong_24fy_other",5),("FY25","taewoong_fy",1468),("26M9","taewoong_q3_other",5)]:
        r=tables(src)[ix][1]
        for label,n in zip(("3개월 이하","3~6개월","6~12개월","1년 초과","매출채권 총액"),r[1:]):
            add(p,label,number(n)*1000,"KRW",f"{src}#{ix}")
        src2="taewoong_q3_other" if p=="26M9" else "taewoong_fy"
        ix2=1 if p=="26M9" else 1464
        rr=tables(src2)[ix2][4 if p=="FY24" else 1]
        add(p,"매출채권 대손충당금",number(rr[-2])*1000,"KRW",f"{src2}#{ix2}")
        add(p,"매출채권 순액",number(rr[-3])*1000-number(rr[-2])*1000,"KRW (note precision 1000)",f"{src2}#{ix2}")
    periods={"FY24":("taewoong_fy",74,1),"FY25":("taewoong_fy",74,0),"25M9":("taewoong_25q3_business",33,0),
       "26M9":("taewoong_q3_business",33,0),"25H1":("taewoong_25h1_business",33,0),"26H1":("taewoong_h1_business",33,0)}
    for p,(src,i,j) in periods.items():
        add(p,"종합물류 처리량",number(tables(src)[i][1][2+j]),"TEU",f"{src}#{i}")
    for y in ("25","26"):
        vals=[next(r for r in rows if r["period"]==y+x and r["unit"]=="TEU") for x in ("M9","H1")]
        add(y+"Q3","종합물류 처리량",vals[0]["value"]-vals[1]["value"],"TEU",vals[0]["source"]+" minus "+vals[1]["source"])
    save("cash_ar_volume",rows)


def check(dataset):
    h=get_pl("taewoong_h1_cfs",3);q=get_pl("taewoong_25q3_cfs",3)
    for k in patterns:
        for y,j in (("25",3),("26",1)):
            assert dataset["태웅로직스",y+"M9"][k]-h[k][j]==dataset["태웅로직스",y+"Q3"][k]
        assert q[k][0]==dataset["태웅로직스","25Q3"][k] and q[k][1]==dataset["태웅로직스","25M9"][k]

