> Notes written while building. File paths are the old ones; see ml/README.md for the new places.

# Simulated creator prices v3 (28 Dec 2026) - PLUGGED IN 28 Dec, 16:02 IST
Same as v2 (see ../v2/README.md) plus two things Shamik asked for. S, A, B and C prices are unchanged from v2.
- FAME, S+ only (137 creators): score 0-100. 0 = 50 lakh subscribers, 100 = 5 crore (log scale); a confirmed Instagram following adds up to 20 points (10 lakh = 0, 5 crore = 20). Price extra: low 10%, usual 10% + 40% x score/100, high 50%. The 10-50% range comes from one Indian calculator with no source; the score is our own formula.
- INSTAGRAM ADD-ON, S+, S and A only, optional, one Reel, never inside the YouTube price. Followers x share who watch (5/10/15%) x Rs per view (0.20/0.40/0.60) x niche factor x size factor, smallest Rs 2,500. The share is an ASSUMPTION: published reach (about 5%) is for brand accounts under 10 lakh followers. Only accounts with instagram_match = ok (52 S+, 137 S, 85 A) get a price.
- S tier was added to the Instagram add-on on 28 Dec, at Shamik's request.
- creator_prices_v3.xlsx: new Fame tab; Calculator has fame score and Instagram followers inputs.
- price_model.py: price(..., tier=, fame_score=), fame_score(), instagram_price().
- creator_prices.csv is private.
- dataset/creators_india.csv has 18 added columns: fame_tag, fame_score, fame_extra, and sim_price_<short_mention|segment|full_video|youtube_short|instagram_reel>_<low|usual|high>. "sim" = simulated. Normal week, no extras. Blank for creators below the minimum videos. All 29 older columns were checked to be identical.
- Update them with scripts/plug_in.py (backs up first to dataset/work/before_prices/, replaces only its own columns).
