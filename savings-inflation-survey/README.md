# Savings and inflation survey

In April 2024 I designed a Google Forms questionnaire on whether Nigerians see foreign currency as a way to protect savings from inflation. 50 people answered.

![Average effectiveness rating by group](chart.png)

## What I found

These figures cover the 48 people who agreed to their answers being used.

- 35 of 48 already knew about the strategy, but only 18 held foreign currency.
- 15 of those 18 held US dollars.
- Holders rated it 3.39 out of 4 for effectiveness, against 2.62 for non-holders (Welch's t-test, p = 0.009).

## What I corrected

My 2024 analysis scored a blank answer as 0. That pulled the non-holders' average down to 1.40, because many of them had skipped the question. Leaving blanks out makes the gap smaller, but it is still significant.

I no longer had the 2024 code, so `analyse.py` is a new version.

## Limits

- The respondents were not chosen at random, and most were in their twenties. They don't represent all Nigerians.
- The rating question was aimed at holders. Only 16 of the 30 non-holders answered it.
- This measures opinion, not whether foreign currency actually protected anyone's savings.

## Files

- `analyse.py` runs the analysis on the Google Forms export.
- `results.csv` compares the two ways of handling blank answers.

Individual answers are not published, to protect the respondents.
