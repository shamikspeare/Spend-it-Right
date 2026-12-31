# Training, data collection and tests
The live app does not need this folder. `pip install -r ml/requirements.txt`, and put `indian_videos_5y.csv` in `data/private/raw/` first. Scripts find their folders through `paths.py` and keep in-between files in `data/private/work/`. Run them from anywhere, for example `python ml/trend_scout/clf.py`.

## Order
| Part | Scripts, in order |
|---|---|
| Long-video views, test on 28 Oct | `influencer_intel/long/`: `topics.py`, `adjust.py 2026-10-28 level oct`, `build2.py oct 2026-10-28 7`, `buildvid.py oct`, `final.py oct` |
| Long-video inputs for today | copy `work/views_long/v.pkl` to `v_orig.pkl`, then `grow.py`, `adjust.py 2026-12-28 level now`, `live.py` (overwrites `v.pkl`, so finish the test above first) |
| Shorts | `influencer_intel/shorts/`: `topics.py`, then `prepare.py`, `build2.py`, `buildvid.py`, `final.py` for `oct 2026-10-28` and `sep 2026-09-28` as above, then `live_shorts.py` |
| Categories and trends | `trend_scout/`: `meaning.py`, `clf.py`, `prior.py`, then `topics.py`, `weekly_categories.py`, `category_trends.py` |
| Campaign Auditor | `campaign_auditor/`: `checks.py`, `score.py`, `get_sponsorblock.py`, `detector.py`, `train_detector.py 0` to `4`, `train_detector.py`, `judge.py`, `growth.py`, `copy_paste.py`, `yama_label.py`, `students.py`, `risk.py`, `add_engagement.py`, `add_dislikes.py`, `live_tables.py`, `add_tags.py`, then from `backend/`: `python -m app.agents.campaign_auditor.label` |
| Prices | `pricing/`: `prices.py`, `b3.py`, `w3.py`, then `plug_in.py` (reads `creator_prices.csv` beside it, so copy the new one there) |

Results are written to `data/private/work/`. Copy a new result to `data/private/live/` yourself once you are happy with it. The exceptions write straight to the live files: the Campaign Auditor scripts and `plug_in.py`. Of these, `add_engagement.py`, `add_dislikes.py`, `add_tags.py` and `plug_in.py` change `creators_india.csv`.

## Tests of the brief (`evaluation/`)
`most_followed/` our picks against the most-followed creators; `campaign_auditor/` planted fakes and engagement; `llm_guess/` our model against a language model's guess; `seven_tests/` the three agents together on past dates; `plan_range.py` whether the range for a whole plan holds.

## Rerun from this folder on 29 Dec 2026
- **Same numbers as before:** planner (147 plans and all 18 checks), title vectors, today's creator inputs, Shorts forecast, weekly category history, trend labels, prices, `checks.py` and `score.py` verdicts, `copy_paste.py`, `add_engagement.py`, `add_dislikes.py`, planted fakes, engagement test.
- **Same within normal retraining noise:** long-video model (errors .829, .600, .526, .492 for the next 1, 5, 10, 15 videos) and Shorts model (.887 for the next 1 against .883 before).
- **Close, not the same:** categories. The step that made the meaning vectors was never saved, so `meaning.py` was rewritten; 94% of videos get the same category. The live app still uses the original file.
- **Same script, slightly different file:** `risk.py` orders videos of the same date differently on each setup, so a few counts move. The original script does the same.
- **Paths updated but not rerun:** everything in `data_collection/`, `growth.py`, `get_*.py`, `yama_label.py`, `students.py`, the fake detector (`detector.py`, `train_detector.py`, `judge.py`, `final_test.py`), `llm_guess/`, `seven_tests/`, `sponsored_*.py`, `picks.py`, `sheet*.py`, `plug_in.py`, `hand*.py`, `bt_cat.py`.
- `seven_tests/` also needs past-date folders that were made by hand and not saved, so it is kept as a record.
