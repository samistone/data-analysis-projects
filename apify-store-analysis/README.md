# Apify Store analysis

The Apify Store is a marketplace for web data tools. Before building one, I wanted to know whether publishing many small tools could work.

![Share of listings by users in the past 30 days](chart.png)

## What I found

I collected 117,348 listings from 6,473 publishers on 25 November 2026.

- 97.0% had fewer than 20 users in the past 30 days, and 17.9% had none.
- The top 1% of listings held 80.7% of all 30-day users.

I dropped the plan to publish many small tools and built one, the [Meetup Events Scraper](https://apify.com/stonet7/meetup-events-scraper).

## Limits

- This is one snapshot. New listings have had less time to find users.
- The store counts users, not income, so this doesn't show what publishers earn.
- One person can use several tools, so adding up users across listings counts some people more than once.

## Files

- `collect.py` downloads the listings from Apify's public API into `store.jsonl`. It can take hours.
- `analyse.py` makes the tables and chart: `python analyse.py store.jsonl`
- `listings_by_users.csv` and `listings_by_pricing_model.csv` hold the totals.

The raw file is about 96 MB, so it isn't included.
