"""Log the day's big movers among Binance USDT perpetual futures.

Uses free public endpoints (no API key). Run once a day after 00:00 UTC.
Writes market_log.csv; running it twice for the same day does not create duplicates.
"""
import csv
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import requests

BASE = "https://fapi.binance.com"
LOG = Path(__file__).parent / "market_log.csv"
MIN_VOLUME_USD = 10_000_000     # skip thinly traded coins
MIN_MOVE_PCT = 10               # daily high versus the previous close
FIELDS = ["date", "symbol", "high_vs_prev_close_pct", "volume_musd", "volume_vs_prev_day",
          "open_interest_change_pct", "funding_rate_pct", "long_short_ratio"]


def get(path, **params):
    for attempt in range(3):
        try:
            r = requests.get(BASE + path, params=params, timeout=15)
            if r.status_code == 429:        # asked to slow down
                time.sleep(10)
                continue
            r.raise_for_status()
            return r.json()
        except requests.RequestException:
            if attempt == 2:
                raise
            time.sleep(2)
    raise RuntimeError(f"No answer from {path}")


def optional(fn):
    """Some coins lack these figures. Leave the cell empty rather than guess."""
    try:
        return fn()
    except (requests.RequestException, RuntimeError, LookupError, ValueError, ZeroDivisionError):
        return None


def measure(symbol):
    now = time.time() * 1000
    days = [k for k in get("/fapi/v1/klines", symbol=symbol, interval="1d", limit=3) if k[6] < now]
    if len(days) < 2:
        return None                         # newly listed
    prev, day = days[-2], days[-1]          # last two finished days
    move = (float(day[2]) / float(prev[4]) - 1) * 100
    volume, prev_volume = float(day[7]), float(prev[7])
    if volume < MIN_VOLUME_USD or move < MIN_MOVE_PCT:
        return None

    def open_interest():
        a, b = get("/futures/data/openInterestHist", symbol=symbol, period="1d", limit=2)
        return round((float(b["sumOpenInterest"]) / float(a["sumOpenInterest"]) - 1) * 100, 1)

    return dict(zip(FIELDS, [
        datetime.fromtimestamp(day[0] / 1000, timezone.utc).strftime("%Y-%m-%d"), symbol, round(move, 1),
        round(volume / 1e6, 1), round(volume / prev_volume, 2) if prev_volume else None,
        optional(open_interest),
        optional(lambda: round(float(get("/fapi/v1/fundingRate", symbol=symbol, limit=1)[-1]["fundingRate"]) * 100, 4)),
        optional(lambda: round(float(get("/futures/data/globalLongShortAccountRatio", symbol=symbol, period="1d", limit=1)[-1]["longShortRatio"]), 2)),
    ]))


def main():
    live = {s["symbol"] for s in get("/fapi/v1/exchangeInfo")["symbols"]
            if s["contractType"] == "PERPETUAL" and s["quoteAsset"] == "USDT" and s["status"] == "TRADING"}
    symbols = [t["symbol"] for t in get("/fapi/v1/ticker/24hr")
               if t["symbol"] in live and float(t["quoteVolume"]) >= MIN_VOLUME_USD / 2]
    with ThreadPoolExecutor(4) as pool:
        rows = [r for r in pool.map(lambda s: optional(lambda: measure(s)), symbols) if r]
    print(f"Checked {len(symbols)} coins, {len(rows)} passed the volume and move filters")
    if not rows:
        return

    new = {(r["date"], r["symbol"]) for r in rows}
    old = []
    if LOG.exists():
        with LOG.open(newline="") as f:
            old = [r for r in csv.DictReader(f) if (r["date"], r["symbol"]) not in new]
    with LOG.open("w", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows(sorted(old + rows, key=lambda r: (r["date"], r["symbol"])))
    print(f"{LOG.name}: {len(old) + len(rows)} rows")


if __name__ == "__main__":
    main()
