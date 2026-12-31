> Notes written while building. File paths are the old ones; see ml/README.md for the new places.

# Language model's guess, repeated by a separate model (28 Dec 2026)
Claude Sonnet, started fresh, told to use only one sheet and no code; its log shows one read and one write. Planning date 28 Oct 2026, average of the next 5 posts. 250 creators each; no names, ids or results in the sheets. The long-video creators are all different from the 250 in the first test. Sample, wording and scoring were fixed before the guesses, and scored once.

Error = mean absolute log error (lower is better). Brackets: 95% interval.
| | Our model | Language model | Recent average | Model better than language model |
|---|---|---|---|---|
| Long videos, views | .555 | .602 | .664 | 7.8% (0.5 to 14.6) |
| Long videos, engagement | .243 | .265 | .277 | 8.5% (3.6 to 13.5) |
| Shorts, views | .682 | .714 | .820 | 4.5% (-0.8 to 9.5), could be chance |
| Shorts, engagement | .253 | .276 | .283 | 8.6% (3.5 to 13.4) |

- Typical miss on views is about the same or slightly better for the language model: 39.2% vs 38.6% (long), 54% vs 51% (Shorts). Our lead comes from fewer big misses.
- The first test (Claude Opus 5.6, which also built the model; 250 other creators) gave 3.2% on long-video views (-2.4 to 8.7). Report both.
- The sheet held the last 10 posts and summary numbers, not every input of our model.
- No 80% range was asked from the language model.
