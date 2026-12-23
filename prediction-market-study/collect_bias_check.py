import json, time
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from fetch_prices import get, parse_t
out={}
months=pd.date_range("2025-07-01","2026-11-01",freq="MS")
for lo_v,hi_v in ((1000,5000),(5000,15000),(15000,50000)):
    for a,b in zip(months[:-1],months[1:]):
        got=0; off=0
        while got<300 and off<1500:
            page=get(f"https://gamma-api.polymarket.com/markets?closed=true&limit=100&offset={off}&volume_num_min={lo_v}&volume_num_max={hi_v}&end_date_min={a:%Y-%m-%d}T00:00:00Z&end_date_max={b:%Y-%m-%d}T00:00:00Z")
            if not isinstance(page,list) or not page: break
            for m in page:
                q=(m.get("question") or "").lower(); ft=m.get("feeType") or ""
                if ft.startswith("sports") or any(w in q for w in (" vs"," o/u","spread","win on 20","draw")):
                    out[m["id"]]=dict(m,bucket=f"{lo_v//1000}k-{hi_v//1000}k"); got+=1
            off+=100; time.sleep(0.25)
    print(lo_v,hi_v,"collected",sum(1 for v in out.values() if v["bucket"]==f"{lo_v//1000}k-{hi_v//1000}k"),flush=True)
def one(m):
    try:
        outs,final=json.loads(m["outcomes"]),json.loads(m["outcomePrices"])
        if len(outs)!=2 or sorted(final)!=["0","1"] or not m.get("closedTime"): return None
        end=parse_t(m["endDate"]); end=end if end.tzinfo else end.tz_localize("UTC")
        closed=parse_t(m["closedTime"]); closed=closed if closed.tzinfo else closed.tz_localize("UTC")
        if closed<end: return None
        tok=json.loads(m["clobTokenIds"])[0]; E=(end-pd.Timedelta(hours=24)).timestamp()
        r=get(f"https://clob.polymarket.com/prices-history?market={tok}&startTs={int(E)-2*86400}&endTs={int(E)}&fidelity=60")
        h=r.get("history",[]) if isinstance(r,dict) else []
        if not h: return None
        return dict(id=m["id"],end=end,bucket=m["bucket"],p0=float(h[-1]["p"]),age=(E-h[-1]["t"])/3600,win0=int(final[0]=="1"),
                    fee=m.get("feeType") if m.get("feesEnabled") else None)
    except Exception: return None
rows=[]
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(one,list(out.values())):
        if r: rows.append(r)
pd.DataFrame(rows).to_parquet("lowvol.parquet",index=False); print("done",len(rows))
