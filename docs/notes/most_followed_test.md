> Notes written while building. File paths are the old ones; see ml/README.md for the new places.

# Budget step (28 Dec 2026)
`Planner().plan(product, category, budget, video='segment', season=None, extras=(), reel_budget=0, niche=None, audience=(), avoid=(), language=(), overrule=(), quotes=None)` returns picks, costs, predicted views with a range, who was left out and why, and clashes.
- Joins the parts, trains nothing. Views: trend-scout/final (Influencer Intel, sponsored-post views). Trust: campaign-auditor/label.py. Prices: sim_price_ columns in dataset/creators_india.csv (SIMULATED). Choice: campaign-auditor/settle.py. None of those files was changed.
- Up to 2 posts per clear creator, 1 for "check first" (half now, half after the check), at most 40% of the budget on one creator.
- `quotes={creator: rupees}` replaces a simulated price with a real one. `reel_budget` sets money aside for Reels; Reel views are not predicted.
- Needs lightgbm and pyarrow; sentence-transformers only to guess the category from a product word.
- check.py: budget limits, holds, half pay, season, quotes, reels, small budgets. demo.txt: three example plans.

## Test on real results (backtest.py)
28 Sep and 28 Oct 2026, 10 niches, Rs 6 lakh and Rs 10 lakh, one 60-90 second segment per creator, new prices from each creator's usual views before that date, real views of the next 5 videos.
- Best views per rupee against the most-followed creators: won 30 of 40, median 1.46x the real views. 17 of 20 on 28 Oct, 13 of 20 on 28 Sep.
- This replaces the older, higher figure (36 of 40, 1.7x to 2.2x), which used a flat Rs 0.70 per view with no niche, size or fame factor.
- An exact optimiser (integer programming) was tried instead of taking the best views per rupee in order: median 1.00x, so no gain on real results. Not used.
- Not covered by this test: Auditor labels, second posts, product-specific views, seasons.

## YouTube Shorts (added 28 Dec)
- `video='youtube_short'`. Views = shorts_forecast.csv: each creator's average over the next 5 Shorts, forecast from data up to 28 Dec 2026 for 922 creators (script: model-plan/shorts/live/live_shorts.py). Shorts younger than 30 days are scaled to their expected 30-day count.
- The live version does not know the topic or length of the next Shorts. On the test dates its error was .653 (28 Sep) and .698 (28 Oct), against .651 and .683 for the tested Shorts model and .824 and .821 for the recent average. The 80% range held 83% and 79%.
- Candidates are creators who cover the product's category in LONG videos; the Shorts forecast is not product-specific and not adjusted for sponsorship. Auditor labels come mainly from long videos.
- Creators without a Short in the last 90 days, a forecast or a Shorts price are left out with a reason.
- Real-result test (backtest_shorts.py), one Short per creator, 10 niches, 2 dates: at Rs 6 and 10 lakh our picks beat the most-followed creators in 31 of 40 cases, median 1.26x the real views (18 of 20 on 28 Oct, 13 of 20 on 28 Sep). At Rs 2 lakh: 19 of 20, median 1.71x. Simulated prices.

## Ranking
Hype is no longer used (Shamik's decision, 28 Dec). Candidates carry engagement_rate, engagement_score, instagram_to_youtube and instagram_led, so settle.py can use them; how they rank creators is decided in campaign-auditor/settle.py.

## Not done
- Ranking by campaign goal. Not connected to the chat page.
