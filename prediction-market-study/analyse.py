"""Does betting on underdogs pay? Compare the first test with the bias check.

Rule: 24 hours before a market closes, if the favourite is priced 0.60-0.90,
buy the underdog. Uses markets.csv, so it runs without collecting anything.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
SPREAD = 0.03                                # cost added to every purchase
rng = np.random.default_rng(1)

d = pd.read_csv(HERE / "markets.csv")
d = d[d.price_age_hours <= 2]                # ignore stale prices
fav_is_first = d.price_24h_before >= 0.5
d["fav_price"] = np.where(fav_is_first, d.price_24h_before, 1 - d.price_24h_before)
d["dog_won"] = np.where(fav_is_first, 1 - d.outcome_won, d.outcome_won)
d = d[d.fav_price.between(0.60, 0.90)].copy()
d["cost"] = 1 - d.fav_price + SPREAD
d["ret"] = np.where(d.dog_won == 1, (1 - d.cost) / d.cost, -1.0)


def add_fee(x):
    """Same bets with the site's exact trading fee added (fee rates were only saved for the bias check)."""
    p = 1 - x.fav_price
    cost = x.cost + x.fee_rate * p * (1 - p)
    return x.assign(cost=cost, ret=np.where(x.dog_won == 1, (1 - cost) / cost, -1.0))


def summary(x):
    # markets that close together are related, so resample whole closing times
    g = x.groupby("end_date").ret.agg(["sum", "size"]).to_numpy()
    i = rng.integers(0, len(g), (2000, len(g)))
    boot = g[i, 0].sum(1) / g[i, 1].sum(1)
    lo, hi = np.percentile(boot, [2.5, 97.5]) * 100
    return pd.Series({"bets": len(x), "underdog_won_pct": x.dog_won.mean() * 100, "avg_cost": x.cost.mean(),
                      "return_per_bet_pct": x.ret.mean() * 100, "ci95_low": lo, "ci95_high": hi})


groups = {
    "First test: final volume $50k+": d[d["sample"] == "first_test"],
    "First test, sports only": d[(d["sample"] == "first_test") & d.sports],
    "Bias check: final volume $1k-$50k": d[d["sample"] == "bias_check"],
    "Bias check, trading fees added": add_fee(d[d["sample"] == "bias_check"]),
    "  $1k-$5k": d[d.final_volume == "1k-5k"],
    "  $5k-$15k": d[d.final_volume == "5k-15k"],
    "  $15k-$50k": d[d.final_volume == "15k-50k"],
}
t = pd.DataFrame({k: summary(v) for k, v in groups.items()}).T
t["bets"] = t.bets.astype(int)
t = t.round({"underdog_won_pct": 1, "avg_cost": 3, "return_per_bet_pct": 1, "ci95_low": 1, "ci95_high": 1})
t.to_csv(HERE / "results.csv", index_label="group")
print(t.to_string())

x = t.iloc[[4, 5, 6, 1]]
fig, ax = plt.subplots(figsize=(8, 4.2))
b = ax.bar([r"\$1k-\$5k", r"\$5k-\$15k", r"\$15k-\$50k", r"\$50k+"], x.return_per_bet_pct,
           color=["#b5483a" if v < 0 else "#1f4e79" for v in x.return_per_bet_pct])
ax.bar_label(b, [f"{v:+.1f}%" for v in x.return_per_bet_pct], padding=3)
ax.axhline(0, color="black", lw=.8); ax.margins(y=.15)
ax.set(xlabel="Total traded by the time the market closed (sports markets)", ylabel="Average return per bet (%)")
ax.set_title("The profit only appears in markets that ended up busy", loc="left", weight="bold")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(HERE / "chart.png", dpi=150)
