#!/usr/bin/env python3
"""fetch_prices.py - for each resolved binary Polymarket market, the outcome-0 price 24h and 6h before resolution."""
import json, subprocess, time
from concurrent.futures import ThreadPoolExecutor
import pandas as pd


def get(u):
    for _ in range(3):
        try:
            r = json.loads(subprocess.run(["curl", "-s", "--max-time", "30", u], capture_output=True, text=True).stdout)
            return r
        except Exception:
            time.sleep(1.5)
    return {}


def parse_t(s):
    return pd.Timestamp(s.replace("+00", "+00:00") if s.endswith("+00") else s)


def one(m):
    try:
        outs, final = json.loads(m["outcomes"]), json.loads(m["outcomePrices"])
        if len(outs) != 2 or sorted(final) != ["0", "1"]:
            return None
        tok = json.loads(m["clobTokenIds"])[0]
        ends = [parse_t(x) for x in (m.get("endDate"), m.get("closedTime")) if x]
        T = min(ends).tz_convert("UTC") if min(ends).tzinfo else min(ends).tz_localize("UTC")
        r = get(f"https://clob.polymarket.com/prices-history?market={tok}&startTs={int((T - pd.Timedelta(days=3)).timestamp())}"
                f"&endTs={int(T.timestamp())}&fidelity=60")
        h = r.get("history", []) if isinstance(r, dict) else []
        if len(h) < 10:
            return None
        s = pd.Series([x["p"] for x in h], index=pd.to_datetime([x["t"] for x in h], unit="s", utc=True))
        row = dict(id=m["id"], q=m["question"], T=T, vol=float(m.get("volume", 0)), win0=int(final[0] == "1"))
        for H in (24, 6):
            x = s[s.index <= T - pd.Timedelta(hours=H)]
            row[f"p0_{H}h"] = float(x.iloc[-1]) if len(x) else None
        return row
    except Exception:
        return None


if __name__ == "__main__":
    ms = [x for x in json.load(open("markets_all.json")) if isinstance(x, dict) and x.get("endDate")]
    df = pd.DataFrame({"i": range(len(ms)), "m": pd.to_datetime([x["endDate"] for x in ms], errors="coerce", utc=True).strftime("%Y-%m")})
    keep = df.groupby("m", group_keys=False).apply(lambda g: g.sample(min(len(g), 400), random_state=1)).i
    ms = [ms[i] for i in sorted(keep)]
    print("sampled", len(ms), flush=True)
    rows = []
    with ThreadPoolExecutor(6) as ex:
        for i, r in enumerate(ex.map(one, ms)):
            if r:
                rows.append(r)
            if i % 1000 == 0:
                print(i, len(rows), flush=True)
    pd.DataFrame(rows).to_parquet("prices.parquet", index=False)
    print("done", len(rows))
