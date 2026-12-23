# Daily market report

A script that runs each night, finds the crypto coins that moved most that day, and adds them to a CSV log.

![Coins logged per day](chart.png)

## What it does

1. Gets the list of active coins from Binance's free public API.
2. Keeps coins with at least $10 million traded and a daily high at least 10% above the previous close.
3. Records volume, open interest (the number of open contracts), funding rate and the long/short ratio.
4. Replaces that day's rows if it runs twice, so there are no duplicates.

## The sample

`sample_log.csv` has 1,874 rows covering 396 coins, from 23 September to 22 December 2026. `check.py` found:

- no duplicate rows and no empty cells
- 12 days out of 91 with no data, mostly 26 November to 3 December

The gaps are left empty and show in the chart.

The sample comes from my longer-running version, which uses slightly different filters and converts funding rates to an 8-hour basis. Its rows won't match a new run exactly.

## Files

- `collect.py` logs the latest finished day: `python collect.py`
- `check.py` runs the quality checks: `python check.py sample_log.csv`

This is a data collection project, not trading advice.
