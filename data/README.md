# Data
`public/` is the censored version. The brief asks us to hide creators' names in anything we submit.
- `auditor_public.csv`: random codes and rounded numbers only.
- `videos_5y_public.csv.gz` (381,172 videos), `videos_2y_public.csv.gz` (100,791), `shorts_public.csv.gz` (78,292): made by `ml/data_collection/censor_videos.py`. No creator id, video id, title, tags or exact day; numbers rounded to 2 significant figures. The channel codes are the same in these three files and unrelated to the codes in `auditor_public.csv`. The training scripts need titles, so they run on `private/`, not on these.
- Before uploading these: YouTube's API policies limit storing statistics to 30 days (III.E.4) and restrict redistribution (III.G.1). Hiding names does not remove that. https://developers.google.com/youtube/terms/developer-policies

`private/` must never be pushed or sent to anyone. It is blocked in `.gitignore`.
- `live/`: what the planner reads, one folder per agent.
- `creator_lists/`: the 1,528 Indian creators (`creators_india.csv`) and the full list. Tags in `creators_india.csv`: `audience` (kids, students, young_adults, families, professionals, patients; an estimate, blank for the 340 creators we do not use), `video_languages` (from recent videos, separate from the older `language`) and `region` (Hindi and English count as all India).
- `raw/`: collected videos with titles and ids. `indian_videos_5y.csv` (209 MB) is only needed to retrain.
- `work/`: in-between files of the training scripts. `evaluation/`: test predictions and picks.
- `one_off_scripts/`: three scripts with real channel ids or handles inside, used once to build the creator list.

Also left out, still in the project files: the raw creator search results (`dataset/work/`), the 126 MB five-year reading and the CRM export with real emails. Only the creator-list scripts in `ml/data_collection` use them.
