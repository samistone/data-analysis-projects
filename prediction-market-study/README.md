# Prediction market study

On a prediction market, people trade on whether something will happen. I tested whether underdogs are priced too low. The first result looked profitable, but it came from a mistake in how I chose the sample.

![Average return per bet by final trading volume](chart.png)

## The rule

24 hours before a market closes, if the favourite is priced between 0.60 and 0.90, buy the underdog. I added 3 cents to every price to cover trading costs.

## What happened

I collected 45,581 closed Polymarket markets from 2024 to 2026, each with at least $50,000 traded, and tested the rule on a sample of them. I then collected a separate set of quieter sports markets as a check.

| Test | Bets | Return per bet | 95% range |
|---|---|---|---|
| First test, markets with $50,000+ traded | 2,297 | +10.6% | +3.6% to +18.1% |
| Check, sports markets with $1,000 to $50,000 traded | 6,027 | -6.9% | -11.3% to -2.6% |
| Same check with the site's trading fees added | 6,027 | -7.8% | -12.1% to -3.4% |

I had only kept markets with at least $50,000 traded **by the time they closed**. Nobody can know that figure a day earlier. Upsets seem to attract more trading, so the filter picked markets where the underdog was more likely to win.

The chart shows the pattern: the rule lost money in the quietest markets and only made money in those that ended above $15,000. I rejected the rule.

**Lesson:** only filter on information that was available when the decision was made.

## Limits

- The check covers sports markets only. In the first test, sports markets alone returned +8.6%.
- The 3 cent cost is an estimate, not a price I actually paid.

## Files

- `analyse.py` reproduces every number above from `markets.csv`.
- `markets.csv` has the 16,574 priced markets used in the two tests.
- Collection scripts, in order: `collect_markets.py`, `fetch_prices.py`, `collect_first_test.py`, `collect_bias_check.py`. They take a while to run.
