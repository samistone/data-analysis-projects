"""Summarise the Apify Store listings saved by collect.py.

Usage: python analyse.py store.jsonl
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).parent
rows = {}
with open(sys.argv[1]) as f:
    for line in f:
        r = json.loads(line)
        rows[r["id"]] = {k: r[k] for k in ("username", "model", "users30", "rating", "reviews")}
d = pd.DataFrame(rows.values())          # one row per listing, duplicates removed

print(f"Listings: {len(d):,} from {d.username.nunique():,} publishers")
print(f"No users in the past 30 days: {(d.users30 == 0).mean():.1%}")
print(f"Fewer than 20 users in the past 30 days: {(d.users30 < 20).mean():.1%}")
top = d.users30.sort_values(ascending=False)
print(f"Share of all 30-day users held by the top 1% of listings: {top.head(len(d) // 100).sum() / top.sum():.1%}")

bands = pd.cut(d.users30, [-1, 0, 4, 19, 99, 999, float("inf")],
               labels=["0", "1-4", "5-19", "20-99", "100-999", "1,000+"])
t = bands.value_counts(sort=False).rename_axis("users_past_30_days").reset_index(name="listings")
t["share_pct"] = (t.listings / len(d) * 100).round(2)
t.to_csv(HERE / "listings_by_users.csv", index=False)
print("\n", t.to_string(index=False))

m = d.groupby("model").agg(listings=("users30", "size"), median_users=("users30", "median"),
                           with_20_plus=("users30", lambda x: (x >= 20).sum())).sort_values("listings", ascending=False)
m["share_with_20_plus_pct"] = (m.with_20_plus / m.listings * 100).round(2)
m.to_csv(HERE / "listings_by_pricing_model.csv")
print("\n", m.to_string())

fig, ax = plt.subplots(figsize=(8, 4.2))
b = ax.bar(t.users_past_30_days.astype(str), t.share_pct, color=["#9db4cc"] * 3 + ["#1f4e79"] * 3)
ax.bar_label(b, [f"{x:.1f}%" for x in t.share_pct], padding=3)
ax.margins(y=.12)
ax.set(xlabel="Users in the past 30 days", ylabel="Share of listings (%)")
ax.set_title("97% of Apify Store listings had fewer than 20 users in a month", loc="left", weight="bold")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(HERE / "chart.png", dpi=150)
