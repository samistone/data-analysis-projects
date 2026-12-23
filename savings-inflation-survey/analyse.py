"""Re-analysis of the April 2024 savings and inflation survey.

Usage: python analyse.py responses.csv   (the Google Forms export, not published)
Only totals are printed or saved, never individual answers.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats

HERE = Path(__file__).parent
raw = pd.read_csv(sys.argv[1])


def col(start):
    return raw[next(c for c in raw if c.startswith(start) and "[" not in c)]


SCORES = {"Very effective": 4, "Somewhat effective": 3, "Not sure": 2, "Not effective": 1}
d = pd.DataFrame({
    "consent": col("Can I rely").fillna("").str.contains("Yes|guess"),
    "holder": col("Do you currently hold").eq("Yes"),
    "aware": col("Were you aware"),
    "currency": col("Which currencies").fillna(""),
    "score": col("For those who hold").map(SCORES),       # blank stays blank
})
print(f"Responses: {len(d)}, with consent to publish: {d.consent.sum()}")
d = d[d.consent]

print(f"Hold foreign currency: {d.holder.sum()} of {len(d)}")
print(f"Knew about the strategy: {d.aware.eq('Yes').sum()} of {len(d)}")
print(f"Holders who hold US dollars: {(d.holder & d.currency.str.contains('USD')).sum()} of {d.holder.sum()}")

out = []
for name, s in {"blank scored 0 (2024 method)": d.score.fillna(0), "blank left out (corrected)": d.score}.items():
    a, b = s[d.holder].dropna(), s[~d.holder].dropna()
    r = stats.ttest_ind(a, b, equal_var=False)
    out.append({"method": name, "holders_n": len(a), "holders_mean": round(a.mean(), 2), "non_holders_n": len(b),
                "non_holders_mean": round(b.mean(), 2), "t": round(r.statistic, 2), "p_value": float(f"{r.pvalue:.2g}"),
                "mann_whitney_p": float(f"{stats.mannwhitneyu(a, b).pvalue:.2g}")})
t = pd.DataFrame(out)
t.to_csv(HERE / "results.csv", index=False)
print("\n", t.to_string(index=False))

x = t.iloc[1]
fig, ax = plt.subplots(figsize=(7, 4))
b = ax.bar([f"Hold foreign currency\n(n = {x.holders_n})", f"Do not hold\n(n = {x.non_holders_n})"],
           [x.holders_mean, x.non_holders_mean], color=["#1f4e79", "#9db4cc"], width=.55)
ax.bar_label(b, fmt="%.2f", padding=3)
ax.set(ylim=(1, 4.2), ylabel="Average rating (1 = not, 4 = very effective)")
ax.set_title("Holders rated foreign currency savings more effective", loc="left", weight="bold")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(HERE / "chart.png", dpi=150)
