"""Data quality checks and a summary chart. Usage: python check.py sample_log.csv"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).parent
d = pd.read_csv(sys.argv[1], parse_dates=["date"])
days = pd.date_range(d.date.min(), d.date.max())
missing = days.difference(d.date)
print(f"{len(d):,} rows, {d.symbol.nunique()} coins, {d.date.min():%d %b %Y} to {d.date.max():%d %b %Y}")
print(f"Duplicate rows (same day and coin): {d.duplicated(['date', 'symbol']).sum()}")
print(f"Days with no data: {len(missing)} of {len(days)}:", ", ".join(f"{x:%d %b}" for x in missing) or "none")
print("Empty cells:", d.isna().sum()[lambda s: s > 0].to_dict() or "none")
print("\nTypical coin in the log (median):\n" + d.select_dtypes("number").median().to_string())

n = d.groupby("date").size().reindex(days)
fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(n.index, n, color="#1f4e79", width=.8)
ax.set(ylabel="Coins logged")
ax.set_title("Coins that passed the filters each day (gaps = no data)", loc="left", weight="bold")
ax.spines[["top", "right"]].set_visible(False)
fig.autofmt_xdate(); fig.tight_layout(); fig.savefig(HERE / "chart.png", dpi=150)
