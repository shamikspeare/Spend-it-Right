> Notes written while building. File paths are the old ones; see ml/README.md for the new places.

# Shorts model (28 Dec 2026)
Separate model, same method and settings as next_1_to_15 (long videos), trained once. Shorts from 1 Apr 2025 on (new Shorts view counting), 76,585 Shorts, 1,041 creators. No August 2026 adjustment. Growth: 80% of day-30 views by day 7.
Only change after a crash: the empty "views 2-4 years ago" input is set to zero for the neural net.

Views, 28 Oct 2026 (28 Sep in brackets); error = mean absolute log error
| Next | Creators | Model | Recent average | Better by | Typical miss | 80% range holds |
|---|---|---|---|---|---|---|
| 1 | 661 (669) | .883 (.862) | 1.153 (1.140) | 23% (24%) | 63% (61%) | 80% (82%) |
| 5 | 478 (539) | .683 (.651) | .821 (.824) | 17% (21%) | 57% (47%) | 78% (81%) |
| 10 | 323 (431) | .593 (.573) | .731 (.737) | 19% (22%) | 49% (45%) | 77% (80%) |
| 15 | 204 (340) | .570 (.557) | .740 (.704) | 23% (21%) | 45% (43%) | 75% (80%) |
Engagement: 4-13% less error; next 15 on 28 Oct (4%) could be chance.
Recent median of 10 is close on typical miss (66/52/45/49% on 28 Oct), better than the model for next 5 and 10, but worse on average error (.920/.768/.730/.781).
Sponsored Shorts: 823 compared; views 15% lower, but it could be chance (28% lower to 1% higher); engagement rate 26% lower. No sponsored adjustment made.
Not done: a language model's guess for Shorts; picks test for Shorts.
Limits: only the latest 100 Shorts per creator were collected.

## Language model test repeated by a separate model (28 Dec 2026)
See ../llm_test_separate/README.md. Long-video views: model 7.8% better (0.5 to 14.6). Shorts views: 4.5% (-0.8 to 9.5), could be chance. Engagement: about 8.5% better on both.
