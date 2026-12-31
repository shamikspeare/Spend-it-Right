> Notes written while building. File paths are the old ones; see ml/README.md for the new places.

# Trend Scout (28 Dec 2026)

Says whether a topic is growing, steady or fading over the next 6 weeks. Uses Amazon's Chronos-3 base as downloaded (Apache 2.0, no training).

## Run
`pip install "chronos-forecasting>=3.0" pandas pyarrow scikit-learn`, then `python topics.py` (weekly histories from indian_videos_5y.csv; paths at the bottom of the file) and `python trend_scout.py` (writes trend_scout_now.csv). Takes about a minute on 3 CPU cores, 3.6 GB memory. The app only needs the saved CSV.

## Signal
Topic's share of all long videos uploaded that week by our 1,188 creators, found by title words (95 hand-written topics in topics.py). Share, because the number of creators in the data grows over time.
Labels: growing = forecast 20%+ above the last 8 weeks, fading = 20%+ below (1/1.2), fewer than 3 videos a week = "too few videos".

## Test on past dates (mean absolute log error of the next 6 weeks' average)
| Topics, dates | Last 8 weeks | 8 weeks x last years' season | Chronos-2 | Chronos-3 |
|---|---|---|---|---|
| 95 hand topics, 18 dates Jul 2025 to Nov 2026 | .232 | .222 | .206 | not run |
| 95 hand topics, 9 of those dates | .235 | .224 | .208 | .193 |
| 300 automatic topics, 18 dates | .196 | .193 | .169 | not run |

Chronos-3 is 18% better than the last-8-weeks rule (95% interval 7 to 32%) and 7% better than Chronos-2 (3 to 11%), ahead on all 9 dates. When it forecast +20% or more, the topic rose 91% of the time (55 calls; 47% rise anyway). For -20%, it fell 73% (104 calls). Weekly 80% range holds 84%.

## Growth is not views
Forecast growth has no link with views against the creator's usual level (rank correlation -0.01, Chronos-2 test). A topic's own past views do (0.45). So never multiply a view prediction by growth; show `views_vs_creator_usual` as a separate signal.

## Limits
- Uploads show what creators make, not what viewers search for.
- low/high in the CSV average the weekly ranges, so they are wider than a true range for the 6-week average.
- Views are counts as of 27 Dec 2026. Up to 500 videos per creator, so older weeks hold fewer creators.
- Title words can mis-tag videos ("gold", "history").
- weekly.parquet comes from stored YouTube statistics: keep it private.

## Wikipedia page views: tested, left out
Weekly article views as a past covariate in Chronos-2, 18 dates. English, 60 topics: error 1.1% lower (95% interval -2.0 to 4.0). Hindi, 31 topics: 2.6% lower (-1.9 to 7.1). Neither is a proven gain. Not tried with Chronos-3. Source: Wikimedia pageviews API; it rate-limits hard, so wiki.py waits between requests.

## Connected to the goal and the views model (28 Dec 2026)
`python scout.py "Promote our new sunscreen to young women"`: goal -> topics -> trend label -> creators with predicted views. No prices or budget split yet.
- Goal to topics: word matching for now, plus a ready prompt for a language model (`ask=`), which may only pick from the 95 topics. The language model step has NOT been run or tested. Goals outside the list return "no topic fits".
- A topic with too few videos borrows the label of a broader one (sunscreen uses skincare) and says so in `trend_from`.
- creator_topic_views.csv (private): 6,849 creator-topic pairs, 1,115 creators, next single long video from 28 Dec 2026. Only creators with 2+ videos on the topic in two years. `sponsored_views` = views x that creator's sponsored effect.
- Views come from the frozen video model (next_1_to_15/models, not retrained). It averages up to 12 real videos on the topic by other creators as stand-ins. Published next-1 forecasts add a second stage that was not saved: correlation with them .9985, error .837 vs .829 on 28 Oct.
- Check on 28 Oct 2026, 3,056 later videos (video-topic pairs), 819 creators. Error in log views: topic name only .783, no topic .800, real title .763, creator's usual level .874. So knowing the topic lowers the error by 2.2% (95% interval 1.0 to 3.5%).
- 80% range: set on those same 28 Oct errors (holds 75 to 84% on creators left out; 81% on public counts). About 8% too high on public counts. Ranges are wide: often 5 to 30 times from low to high.
- The first creators listed are simply the ones with the most predicted views, not the best value for money.
- Code: connect/ (run order: svd topics.py from model-plan/after_august, adjust.py and build2.py for 28 Oct, bt.py, grow.py, adjust.py for 28 Dec, live.py, topic_views.py).

# Categories replace the 95 topics (28 Dec 2026, asked by Shamik)
Folder categories/. The sections above describe the earlier 95-word version; scout.py and creator_topic_views.csv belong to it.
- Tree: 13 sectors, 49 categories (category_list.md), written by Claude, not yet reviewed by Shamik.
- Videos sorted by a small trained classifier (text meaning vectors from potion-multilingual-128M + words + the creator's usual categories), learned from 153,086 titles that clearly name one category. Checked against labels Claude gave by hand before seeing the result: 81% right category, 89% right sector on 80 fresh videos (a first 148 were used to choose settings). Videos under 50% confidence are left out (14%).
- Trend, Chronos-3, 9 past dates: error .124 vs .146 for "last 8 weeks", 15% better (7 to 23%). Labels now start at 10%: called up 38 times, 84% rose; called down 50 times, 90% fell.
- Views on 28 Oct, 5,655 later videos: knowing only the category lowers the error by 1.0% (0.1 to 1.8%); knowing the product word lowered it by 2.2% (earlier test, other videos). So the category gives the trend, and the product word picks the stand-in videos when at least 20 videos by 5 creators mention it.
- Any product word works (live_scout.py, about 1 second each). Creators need 5+ videos in the category in two years.
- Guardrail: a language model may only name a category on the list, and a small meaning model (multilingual-e5-small) must have it in its top 3, otherwise the manager is asked. The meaning model alone: 74% right of 104 test products, 87.5% in its top 3. No language model has been run yet.
- Known mistakes: One channel with "Cafe" in its name land in restaurants; ghee and similar short words are not understood by the meaning model.
- Paths in the scripts point to the original machine (since changed).

# Run the current version: final/ (28 Dec 2026)
`pip install -r final/requirements.txt`, then `python final/live_scout.py`. Checked from a copied folder: same output. Downloads multilingual-e5-small on first use. PRIVATE: holds channel ids, titles and stored YouTube statistics, so don't put this folder on GitHub.
The 10% growing/fading cut-off was chosen after seeing the same 9 test dates, so its 84% and 90% hit rates may be a little flattering. "Growing" means more videos made, not more views. The forecast is fixed at 21 Dec 2026; category_trends.py makes a new one from newer data.
