#!/usr/bin/env python3
"""Fetch Apify Store listings (public API, no token needed) into data/store.jsonl.

The public store API stops paging deep (~offset 15k), so we page the default
listing and then page again per category to reach the long tail. Dedup by id.
"""
import json, ssl, sys, time, urllib.request, urllib.parse
from pathlib import Path

try:
    import certifi
    CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    CTX = ssl.create_default_context()

OUT = Path(__file__).parent / "store.jsonl"
API = "https://api.apify.com/v2/store"
PAGE = 1000

def get(params):
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60, context=CTX) as r:
                return json.load(r)["data"]
        except Exception as e:
            print(f"  retry {attempt+1}: {e}", file=sys.stderr)
            time.sleep(3 * (attempt + 1))
    return None

def primary_price(pi):
    """Return (model, usd_per_primary_event_free_tier, monthly_rent)."""
    if not pi:
        return ("FREE", None, None)
    model = pi.get("pricingModel")
    if model == "PAY_PER_EVENT":
        evs = (pi.get("pricingPerEvent") or {}).get("actorChargeEvents") or {}
        for e in evs.values():
            if e.get("isPrimaryEvent"):
                if "eventPriceUsd" in e:
                    return (model, e["eventPriceUsd"], None)
                t = (e.get("eventTieredPricingUsd") or {}).get("FREE") or {}
                return (model, t.get("tieredEventPriceUsd"), None)
        return (model, None, None)
    if model == "PRICE_PER_DATASET_ITEM":
        return (model, (pi.get("pricePerUnitUsd")), None)
    if model == "FLAT_PRICE_PER_MONTH":
        return (model, None, pi.get("pricePerUnitUsd"))
    return (model, None, None)

def slim(it):
    s = it.get("stats") or {}
    model, ppe, rent = primary_price(it.get("currentPricingInfo"))
    return {
        "id": it["id"], "title": it.get("title"), "name": it.get("name"),
        "username": it.get("username"), "url": it.get("url"),
        "description": (it.get("description") or "")[:400],
        "categories": it.get("categories") or [],
        "notice": it.get("notice"), "verified": it.get("isVerified"),
        "model": model, "price_primary": ppe, "rent": rent,
        "users": s.get("totalUsers", 0), "users7": s.get("totalUsers7Days", 0),
        "users30": s.get("totalUsers30Days", 0), "users90": s.get("totalUsers90Days", 0),
        "runs": s.get("totalRuns", 0),
        "rating": s.get("actorReviewRating", 0), "reviews": s.get("actorReviewCount", 0),
    }

def page_all(base, seen, fh, label):
    off, new = 0, 0
    while True:
        d = get({**base, "limit": PAGE, "offset": off})
        if not d or not d.get("items"):
            break
        for it in d["items"]:
            if it["id"] in seen:
                continue
            seen.add(it["id"]); new += 1
            fh.write(json.dumps(slim(it)) + "\n")
        off += PAGE
        if off >= d.get("total", 0):
            break
    print(f"{label}: +{new} (total {len(seen)})", flush=True)

def main():
    seen = set()
    with OUT.open("w") as fh:
        page_all({"sortBy": "popularity"}, seen, fh, "popularity")
        page_all({"sortBy": "newest"}, seen, fh, "newest")
        # discover categories from what we have
        cats = {}
        for line in OUT.read_text().splitlines():
            for c in json.loads(line)["categories"]:
                cats[c] = cats.get(c, 0) + 1
        for c in sorted(cats, key=cats.get, reverse=True):
            for sort in ("popularity", "newest"):
                page_all({"category": c, "sortBy": sort}, seen, fh, f"{c}/{sort}")
    print("done", len(seen))

if __name__ == "__main__":
    main()
