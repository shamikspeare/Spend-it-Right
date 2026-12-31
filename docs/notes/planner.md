> Notes written while building. File paths are the old ones; see ml/README.md for the new places.

# Planner: the three models as one (28 Dec 2026)
Use this instead of budget-step/budget_plan.py (kept, unchanged). `planner.py` = live plans with the manager's filters, `joint.py` = the rules, `angles.py` = related topics (written by hand, unreviewed), `check.py` = 18 rule checks, all pass, `demo.txt` = 3 example plans. No language model.

worth of a booking = predicted views x trust (clear 1, check first .7, hold = out) x mood (.9 if the audience was colder than 90% of its niche and on most videos of the year) x topic (own 1; related: growing .9, steady .8, fading = not used) x goal (views; engagement = like+comment rate; balanced = in between). Money goes to the best worth per rupee, at most 40% per creator and 2 posts.
Trend Scout now changes plans: it decides which related topics are used and how much money they may get (own topic growing 10%, steady 25%, fading 40%). Growth never raises predicted views.
The old tie-breaks (engagement score, trend, Instagram) are gone; engagement now counts through the goal.

Filters: ads (short_mention = shout-out, segment, full_video, youtube_short, any mix), goal, sizes, niches, language, audience, avoid, related topics on/off, must / keep out, season, extras, real quotes.

YouTube Shorts: own topics (new sorter: 78,292 Shorts, 68% sorted, agrees with 85% of titles that clearly name one category; those words were partly seen in training on long titles), own forecast, own price range, own engagement rate. No trend forecast from Shorts yet; the long-video trend is used.

Comments: 6,564 videos, up to 6 per creator, one for each 2 months of the past year, YouTube's "Top comments" order, about 17 from each = top 100 per creator. Recent months count more (half-life 4 months). 1,120 creators have enough. Teacher labels: Yama + Hinglish people-labelled comments; the Tamil set was not reloaded. 99 creators are "cold" now. In tests mood changed results by about 0-1%.

## Settings check on 28 Sep, all topics with 10+ creators
Kept: 2 posts, 40% limit, related topics on. One change came from this check: with mixed ad types and an engagement goal, likes now count the same on every ad type.

## 7 tests on 28 Oct (chosen before results were seen; tests/seven_tests.csv)
Real later results, normal videos, simulated prices. Lakh views; likes+comments in thousands.
| Test | Most-followed | Old layer | New |
|---|---|---|---|
| electric scooter, segment, views, 10 lakh | 32.3 / 53 | 36.3 / 60 | 38.9 / 68 |
| sunscreen, segment, views, 10 lakh | 34.1 / 24 | 63.3 / 46 | 61.4 / 50 |
| earbuds, segment, views, 10 lakh | 32.6 / 33 | 47.2 / 49 | 42.5 / 51 |
| protein powder, segment, engagement, 10 lakh | 33.4 / 20 | 79.6 / 69 | 81.0 / 92 |
| smartphone, shout-out, balanced, 5 lakh | 28.8 / 33 | 30.5 / 43 | 29.3 / 59 |
| lipstick, Shorts, views, 3 lakh | 37.1 / 62 | 48.5 / 76 | 205.7 / 87 |
| credit card, segment + Shorts, balanced, 10 lakh | 35.0 / 31 | 41.6 / 136 | 64.1 / 152 |
- Lipstick is luck: one Short got 8.6 crore views. With each creator's median later post it is a tie with most-followed (30.1 v 30.2) and below the old layer (31.8). On that median measure the other six still beat most-followed; against the old layer the new one wins 3 of 7.
- Scooter, sunscreen and earbuds were already tested earlier the same day with the old layer.
- Afterwards, every topic was run by script on 28 Oct, nothing changed after it: new v old, segments, views goal: +18% views, +10% likes+comments; Shorts +19% / +20%. Balanced goal, segments: +14% / +53%. Almost all of the views gain comes from related topics. In the 7 tests, own topic only gave more views in 4 of 7.

## Limits
- Related topics bring views, but those viewers may care less about the product; .8 and .9 are our judgement, as are trust .7 and mood .9.
- Past-date tests use Auditor version 2 rebuilt for that date (videos known then). Version 3, dislikes, daily readings and the copy-paste check use data read later, so they are only in the live planner.
- "Top comments" order and all counts are as read in December; comments and videos after the test date were removed.
- Shorts topics are sorted with a model that saw all titles. Creators without 3 later posts are left out of both sides.
- Trend Scout's live forecast is fixed at 21 Dec 2026. PRIVATE folder: creator codes.
