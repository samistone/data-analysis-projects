import json, subprocess, time
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from fetch_prices import get, parse_t
seen=set(pd.read_parquet("prices.parquet").id)
ms=[x for x in json.load(open("markets_all.json")) if isinstance(x,dict) and x.get("endDate") and x["id"] not in seen]
df=pd.DataFrame({"i":range(len(ms)),"end":pd.to_datetime([x["endDate"] for x in ms],errors="coerce",utc=True)})
df=df[(df.end>="2025-07-01")&(df.end<"2026-10-17")]
keep=df.groupby(df.end.dt.strftime("%Y-%m"),group_keys=False).apply(lambda g:g.sample(min(len(g),700),random_state=7)).i
ms=[ms[i] for i in sorted(keep)]; print("validation markets",len(ms),flush=True)
def one(m):
    try:
        outs,final=json.loads(m["outcomes"]),json.loads(m["outcomePrices"])
        if len(outs)!=2 or sorted(final)!=["0","1"] or not m.get("closedTime"): return None
        end=parse_t(m["endDate"]); end=end if end.tzinfo else end.tz_localize("UTC")
        closed=parse_t(m["closedTime"]); closed=closed if closed.tzinfo else closed.tz_localize("UTC")
        if closed<end: return None
        tok=json.loads(m["clobTokenIds"])[0]; E=end-pd.Timedelta(hours=24)
        r=get(f"https://clob.polymarket.com/prices-history?market={tok}&startTs={int((E-pd.Timedelta(days=2)).timestamp())}&endTs={int(E.timestamp())}&fidelity=60")
        h=r.get("history",[]) if isinstance(r,dict) else []
        if not h: return None
        last=h[-1]; age=(E.timestamp()-last["t"])/3600
        return dict(id=m["id"],q=m["question"],end=end,p0=float(last["p"]),age_h=age,win0=int(final[0]=="1"),vol=float(m.get("volume",0)))
    except Exception: return None
rows=[]
with ThreadPoolExecutor(6) as ex:
    for i,r in enumerate(ex.map(one,ms)):
        if r: rows.append(r)
        if i%1000==0: print(i,len(rows),flush=True)
pd.DataFrame(rows).to_parquet("valid.parquet",index=False); print("done",len(rows))
