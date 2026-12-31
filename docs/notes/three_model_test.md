> Notes written while building. File paths are the old ones; see ml/README.md for the new places.

# Three models together, 3 product keywords (28 Dec 2026)
Date played: 28 Oct 2026. Rs 10 lakh each, segments, SIMULATED prices, no language model. Real views = average of each creator's next 5 long videos (3+ needed) x posts; normal videos, not sponsored posts.

| Real views, lakh | Views model only | + Trend Scout | All three | Most-followed |
|---|---|---|---|---|
| electric scooter (growing) | 32.7 | 32.7 | 36.3 | 32.3 |
| sunscreen (steady) | 76.2 | 76.2 | 63.3 | 34.1 |
| earbuds (fading) | 47.2 | 47.2 | 47.2 | 32.6 |

- All three beat most-followed 3 of 3 (+12%, +85%, +45%). Same result with each creator's median video: 26.0 v 24.3, 34.8 v 22.9, 40.3 v 25.3.
- Trend Scout changed no pick. Auditor labels alone changed no pick either (they set half payment for 2 scooter picks). All changes came from the engagement-score tie-break in settle.py: scooter +11%, sunscreen -17%. Across the three, views model only 156.1 v all three 146.8.
- Most-followed plans paid Rs 86,000 for 6 posts by 3 creators the Auditor had flagged (2 hold, 1 check first), about 10,600 real views in all. But two other flagged creators (one creator, one creator) did better than predicted.
- Trend labels on that date, 49 categories: 12 called growing or fading, 9 moved the right way (trend_oct.csv).

## What was known on 28 Oct
- Rebuilt for that date: views inputs, trend forecast (weeks to 25 Oct), Auditor number rules and retrained detector (videos to 28 Sep), engagement score, usual views for prices.
- Left out of the Auditor because it was collected later: comments, daily readings, 2025 comparison, Instagram tie-break.
- Still from December: view and like counts, subscriber counts, S+ fame score, the video topic sorter and text vectors. Detector training used today's counts for old videos.
- Creators without 3 later videos were left out of both sides: 3 of 15, 17 of 69, 6 of 37.
- Keywords were chosen from trend label and creator counts, before any result was seen. Three cases are too few to prove a size of gain.
- Scripts used /tmp/w as the working folder. PRIVATE: creator codes.
