# Trained models
One folder per model and version. To use a retrained model, save it as `v2` with the same file names and set `VIEWS_VERSION=v2` in `.env`; `v1` keeps working.
- `influencer_intel/v1`: long-video views (LightGBM) and its range settings. Used live.
- `influencer_intel_shorts/v1`: Shorts views. The live app reads the saved forecast instead.
The Campaign Auditor's fitted model is in `data/private/work/campaign_auditor`, because it was saved with creator codes. Trend Scout uses Chronos-3 as downloaded.
