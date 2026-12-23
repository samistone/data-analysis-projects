import json, subprocess, time, pandas as pd
def get(u):
    for _ in range(3):
        try:
            r=json.loads(subprocess.run(["curl","-s","--max-time","40",u],capture_output=True,text=True).stdout)
            return r if isinstance(r,list) else []
        except Exception: time.sleep(2)
    return []
out={}
months=pd.date_range("2024-01-01","2026-11-01",freq="MS")
for a,b in zip(months[:-1],months[1:]):
    off=0; n0=len(out)
    while off<2000:
        page=get(f"https://gamma-api.polymarket.com/markets?closed=true&limit=100&offset={off}&volume_num_min=50000&end_date_min={a:%Y-%m-%d}T00:00:00Z&end_date_max={b:%Y-%m-%d}T00:00:00Z")
        for x in page: out[x["id"]]=x
        if len(page)<100: break
        off+=100; time.sleep(0.25)
    print(f"{a:%Y-%m}: +{len(out)-n0}",end=" | ",flush=True)
json.dump(list(out.values()),open("markets_all.json","w")); print("\ntotal",len(out))
