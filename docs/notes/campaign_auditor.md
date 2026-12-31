> Notes written while building. File paths are the old ones; see ml/README.md for the new places.

# Campaign Auditor (third version, 28 Dec 2026)
Checks if a creator's numbers can be trusted and if they suit the brand, then turns that into spend. 1,188 Indian creators, long videos. A flag means "check this", never "fake". PRIVATE: files hold creator codes and video ids. Only `auditor_public.csv` (random codes, no ids or handles) is made for sharing.

## Steps
1. `checks.py`, `score.py` (rules): LightGBM learns normal likes and comments for a video's views, niche, size, length and age. Then compare with the same niche and size; Isolation Forest, LOF and ECOD vote; Benjamini-Hochberg at 10%.
2. `detector.py`, `real_viewers.py`, `train_detector.py`, `judge.py` (version 3): two models vote equally, our LightGBM and the ready-made TabICL v2. Both compare real creators with 8 kinds of planted fakes, now including views and likes bought together. They see the creator's own older videos, the largest lasting change in their history, Shorts, lifetime views, and SponsorBlock's count of real viewers where it exists. Alarm "some" = about 2% of honest training creators (set apart for creators with and without that count), "strong" = 0.5%. `closest_to` in detector.csv says which planted type it resembles. Order: `get_sponsorblock.py`, `detector.py`, `train_detector.py 0` to `4`, `train_detector.py`, `judge.py`, `label.py`. Needs `pip install tabicl`; about 70 seconds a fold on 4 cores. Version 2 is in `old/v2/`.
3. `growth.py` (new): daily readings, and 2025 likes and subscribers from SponsorBlock metadata, show views that arrive without likes. Rerun it as more daily readings come in.
4. `copy_paste.py`: near-copy comments and bursts, after CollATe (arXiv 2005.06243).
5. `yama_label.py`, `students.py`: comment mood and audience. The mood model now also learns from people's labels, not only from Yama.
6. `risk.py`: risky subjects by clear words. The co-pilot's language model should re-read the shortlist's titles.
7. `label.py`: `audit(creator, audience, avoid, language)` gives clear (full spend), check first (half now, half after checking) or hold (none). Hold needs two different checks to agree, one strongly.
8. `settle.py`: settles clashes. Order: trust, then predicted result per rupee (`goal='views'`, or `goal='engagement'` for likes and comments per rupee), then for close calls (within 10%) engagement score, topic trend, Instagram ratio. The manager can overrule. Used by `budget-step/budget_plan.py`.
9. `engagement.py`, `add_engagement.py`: engagement rate and score, in `dataset/creators_india.csv`. Hype was removed on 28 Dec at Shamik's request (code in `old/`, last CSV with hype in dataset/work/auditor/).

10. `get_real_likes.py`, `add_dislikes.py` (28 Dec, Shamik's rule): dislikes from Return YouTube Dislike. Dislike share = dislikes / (likes + dislikes). Estimated share over 30% disqualifies the video; one such video = check first, two = hold. Add-on users clearly over 30% = a note only, because they dislike more than ordinary viewers. The engagement score falls from no cut at the niche's normal share to zero at 30%, and the rate loses estimated dislikes. Order: `add_engagement.py`, `add_dislikes.py`, `label.py`. Old values stay in the `_before_dislikes` columns.

## Outside sources used
- Return YouTube Dislike (returnyoutubedislike.com, link back required, 100 a minute and 10,000 a day): 9,228 videos of our creators read on 28 Dec. Only video ids were sent. All dislikes are estimates.
- SponsorBlock segment table (CC BY-NC-SA 4.0, so not for commercial use; Hugging Face copy labofsahil/sponsorblock-dataset, 16 Dec 2026): how often real people with the add-on passed a marked part of a video. Bought views should not raise it (our assumption). 21,044 of our long videos, but only 142 creators have 5+ recent ones. Submitter ids were dropped.
- TabICL v2 (soda-inria, BSD-3, arXiv 2602.11139): ready-made table model.
- Hinglish YouTube comments with people's labels (shae2977, CC BY 4.0, 3,190) and DravidianCodeMix Tamil (CC BY 4.0): mood training.
- potion-multilingual-128M (text model), Yama (Apache-2.0).
- SponsorBlock YouTube metadata (CC BY 4.0): 2025 counts for 366 of our creators.
- ABOME (zenodo 4437987, CC BY 4.0): real videos and channels from a like, comment and subscriber exchange, 2019. 77% of its videos have under 1,000 views and 1% over 100,000, with no history per creator, so it cannot train a detector for our creators. Used for one number: its 32 channels with 10K-60K subscribers typically had 1 subscriber per 68 lifetime views, ours 1 per about 270. At or above that level a creator gets a note (36 creators); the label does not change. Raw files deleted (they held commenter names).
- Not used: Castaldo fake-views data (French, hourly counts), Kratt (English, weak labels). No labelled set of Indian creators with real fakes was found.

## Result without a brand
1,075 clear, 105 check first, 8 hold, with the dislike rule (version 2: 1,073 / 105 / 10). 1 video disqualified, 11 flagged, 157 creators lost 5+ points of engagement score.

## Final test of version 3, run once (`final_test.py`, `final_test.csv`)
Fakes planted into 278 normal creators the models never saw, with new random numbers. Alarm levels were fixed before. Both versions scored the same planted creators. "New kind" was never used in training version 3. The last column covers only the 39 kept-out creators with SponsorBlock counts, so it is rough.

| Planted fake | Version 2 | Version 3 | Version 3, with real-viewer count |
|---|---|---|---|
| fixed packs of views and likes (new kind) | 34% | 76% | 90% |
| likes on recent videos | 85% | 95% | 95% |
| likes on some videos | 86% | 94% | 97% |
| views and likes together, random shares | 8% | 31% | 49% |
| subscribers | 41% | 59% | 72% |
| **Honest creators wrongly flagged** | 2% | 1% | 3% |
| views and subscribers (new kind) | 92% | 88% | 95% |
| views growing slowly (new kind) | 88% | 84% | 97% |
| views on all recent videos | 73% | 76% | 87% |
| views on every fifth video (new kind) | 64% | 73% | 97% |
| views on every video ever | 53% | 56% | 56% |
| views on some videos | 64% | 66% | 77% |
| views on the latest videos | 69% | 68% | 74% |
| views with some likes added (new kind) | 18% | 42% | 54% |
| views, likes and comments all bought (new kind) | 5% | 8% | 5% |

These kept-out creators were also used in version 2's test, but never to train or tune. Slightly worse than version 2: views growing slowly, views with subscribers. The version 2 test table is in `old/v2/README.md`.

## Mood model against people's labels
Hinglish: right 52% before, 62% now (three moods). Telling insults apart in Tamil: AUC 0.64 before, 0.83 now.

## Engagement rate and score (28 Dec 2026)
Rate = likes + comments for each 100 views, expected on the next videos. YouTube's August 2026 counting change halved everyone's rate (about 2.3% in July, 1.1% in September), so each half-month's market level is taken out first. LightGBM and ridge (27 inputs: likes, comments, older and newer videos, trend, spread, views, length, subscribers, sponsored share and more) predict only the correction to the creator's recent weighted average. Training dates whose results fall in the change are left out.
Score = expected rate against normal for the niche at similar views and length, ranked 0-100 inside the niche.
Check on later videos (`engagement_test.txt`; next 5 videos, error = mean absolute log error):
| Date | Creators | Plain median of 40 | Ours | Bias | Slope (1 = right) |
|---|---|---|---|---|---|
| 1 Jun | 943 | .191 | .170 | 0% | .98 |
| 28 Sep | 956 | .579 | .253 | +19% (too high) | .95 |
| 28 Oct | 855 | .394 | .193 | -4% | .99 |
Training error .166. Most of the gain is the August fix; the weighted average alone gets .173, .263, .194, so the models add little. The August dates were dropped from training after a first run showed an 11% bias on 28 Oct, so 28 Oct is not a fully untouched check. September is off because the change had only just happened.
Columns: engagement_rate, engagement_normal_rate, engagement_score, engagement_trend, engagement_videos, comment_mood (rank 0-100, separate), creator_type (YouTuber, Instagram influencer if the ratio is above 1, unknown), instagram_score (tie-break only). 1,173 creators have a score; hidden likes or too few videos are blank.

## Hype test (`old/hype_test.py`, 28 Dec 2026)
Hype rebuilt from videos up to 7 days before 28 Sep and 28 Oct 2026, compared with each creator's next 5 videos. Comment mood left neutral, because comments came from the newest videos. Instagram and subscriber counts are today's.
- Top third against bottom third of hype in a niche: median views 320K vs 30K and 276K vs 32K; engagement 1.4% vs 0.7-0.8%. Views are part of hype, so much of this is size.
- Against the views forecast: rank correlation 0.06 (95% interval 0.01 to 0.11), so almost nothing new.
- Shortlist of 20 by predicted views per rupee, pick 5: the 10% hype factor changed the views per rupee in 1 of 20 niche/date cases, for the worse. In 400 resamples: typically 3% worse (20% worse to 3% better). Picking by hype alone gave under half the views per rupee. Prices are SIMULATED from usual views.
- Sponsored videos (5,468 videos, 421 creators, 7 dates): hype over 60 had median 270K views and 2.4% engagement, under 40 had 23K and 1.4%. Against their own normal videos: 25% lower vs 3% lower.

## Limits
- Planted fakes are our guess of what fakes look like. No real fakes among large Indian creators were available to test on.
- Weak when views, likes and comments are all bought in step (8%), and when views and likes are bought together in random shares (31%).
- Real-like counts (Return YouTube Dislike `rawLikes`) were tried as extra detector inputs and left out: in the training folds likes stayed at 89-91%, views on all recent videos fell from 74% to 66%. Creators differ too much in how many viewers use the add-on. Code in `old/real_likes_not_used/`. The kept-out test was not run again.
- Shamik said on 28 Dec to leave two cases: views, likes and comments all bought together, and slow-growing fake views.
- `trend` is one label for the whole product, so in a one-product plan every candidate has the same trend and it never changes the picks (checked 28 Dec: 2 of 2 plans identical without it).
- Shorts-only creators are judged on long videos.
- Prices are simulated.
- Counts were read on 27 Dec 2026. Notes say so after 30 days. Creators can delete comments.
- Run Python from a local folder such as /tmp, because the project folder can drop during a run.
