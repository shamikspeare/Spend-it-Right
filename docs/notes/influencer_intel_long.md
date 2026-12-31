> Notes written while building. File paths are the old ones; see ml/README.md for the new places.

# Influencer Intel: next 1, 5, 10 and 15 videos (28 Dec 2026)

One example = one creator on one planning date. Main test date 28 Oct 2026; second check 28 Sep 2026. Error = mean absolute log error. "Typical miss" = median |predicted / real - 1|.

## Setup
- Videos count as history after 7 days (was 30). Young videos are scaled up with a growth curve (79% of day-30 views at day 7), and matching noise is added in the examples. Today's counts stand in for the counts on the planning date.
- Kalman filter per creator: hidden level and damped trend.
- Views: a per-video LightGBM feeds an average-level LightGBM. Next 1 uses that; next 5, 10, 15 mix it 2:1 with a small neural net. Engagement: LightGBM only.
- 80% range: quantile models plus conformal correction, widened for the August 2026 view-counting change.
- Topic and length of the next videos are inputs (they come from the campaign plan).
- Choices were made on earlier dates. Left out for no gain: Shorts (100-creator sample), growth rate, hour, weekday.

## Results: views, 28 Oct (28 Sep in brackets)
| Next | Creators | Model error | Recent average | Better by | Typical miss | 80% range holds |
|---|---|---|---|---|---|---|
| 1 | 1,097 | .829 (.746) | 1.025 (.897) | 19% (17%) | 59% (51%) | 77% (83%) |
| 5 | 693 | .600 (.594) | .672 (.668) | 11% (11%) | 41% (41%) | 79% (82%) |
| 10 | 433 | .526 (.544) | .595 (.613) | 12% (11%) | 34% (36%) | 80% (81%) |
| 15 | 276 | .492 (.491) | .562 (.591) | 12% (17%) | 32% (32%) | 79% (82%) |

Engagement is 10-13% better on 28 Oct and 13-25% on 28 Sep; ranges hold 82-91%, a little too wide. Full numbers: results_*.json.
Same 686 creators, next 5, 28 Oct: previous version .662, this one .601; typical miss 45% to 41%.

## Language model's guess (28 Oct, next 5)
250 random creators without names, ids or results. Views: model .650, guess .672, recent average .693; model better by 3% (95% interval -2% to 9%), so NOT a proven win. Engagement: .245 vs .275, 11% better (5% to 16%).
The first 100 were a tie on views (guess slightly ahead), so 150 more were added after seeing that; all 250 are pooled. Claude Opus 5.6 made the guesses, built the model and knew overall results. Repeat with a separate model.

## Picks against the most-followed (Rs 10 lakh per niche, one post each, SIMULATED prices)
Price = Rs 0.70 x recent median, and x recent average as a check. Ours won 9 of 10 niches on each date under each price (36 of 40). Median 1.7x the real views on 28 Oct and 2.2x on 28 Sep with the median price; 1.4x and 1.7x with the average price. A no-ML rule (recent average against median) gets close under the median price (median lead 1.1x and 1.3x). Subscribers are from 26 Dec 2026. Real views = average of the next 5, not sponsored posts.

## Limits
- The recent median has a similar typical miss on 28 Oct (58/40/39/35%), though a larger average error.
- Views are guessed about 9-14% too high on 28 Oct.
- Estimated luck floor (15 videos before and 15 after known, other sample): .838/.595/.530/.505. Little room is left without new information.
- 28 Oct was scored several times across versions.
- Next 10 and 15 only cover creators who upload often enough.
- Creator ids are internal; keep raw data private.

## Sponsored videos (added 28 Dec 2026)
- YouTube's paid-promotion flag marks 16,725 of 381,172 videos. 13,182 of them (597 creators) could be compared with the same creator's normal videos within 90 days: views 10% lower (95% interval 4-16%; per-video average on a log scale), engagement rate 3% lower. Weakest: education -28%, tech -26%, health -21%. No clear gap in entertainment, finance, food, lifestyle, travel. This is a comparison, not proof that sponsorship causes the drop.
- KEPT: for a sponsored post, multiply the normal forecast by a creator-specific sponsored effect. It comes from a per-video model that sees the flag and the creator's own past sponsored gap (shrunk to the niche); effect = its forecast with the flag on / flag off.
- Error on sponsored videos: earlier dates .707 to .688 (2.7% better, 1.4-4.1), 1,618 videos; 28 Oct and 28 Sep together .863 to .829 (3.9% better, 1.1-6.8), 298 videos. Across all videos the change is about 0.1%, because about 4% are sponsored.
- Still too high for sponsored videos on the two final dates: about 18% on a log scale (was 26%).
- sponsored/sponsored_effect_by_creator.csv: expected effect per creator on 28 Oct 2026. Creators without sponsored history mostly get a small effect, which may be too kind.
- Not done: engagement forecast for sponsored posts; budget picks not rerun with this.

## Language model test repeated by a separate model (28 Dec 2026)
See ../llm_test_separate/README.md. Long-video views: model 7.8% better (0.5 to 14.6). Shorts views: 4.5% (-0.8 to 9.5), could be chance. Engagement: about 8.5% better on both.
