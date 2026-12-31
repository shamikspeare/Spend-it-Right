"""Every folder, file and setting the app uses. Change a path or a model version here and nowhere else."""
import os
os.environ.setdefault('HF_HUB_DISABLE_XET','1')  # plain model downloads work behind more firewalls
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def _read_env(f):
    """Reads KEY=value lines from .env. Values already set on the computer win."""
    if f.exists():
        for l in f.read_text(encoding='utf-8').splitlines():
            k,e,v=l.strip().partition('=')
            if e and k and not k.startswith('#'):os.environ.setdefault(k.strip(),v.strip().strip('"\''))
_read_env(ROOT/'.env')
# folders
DATA=Path(os.environ.get('DATA_DIR') or ROOT/'data');PRIVATE=DATA/'private';PUBLIC=DATA/'public';LIVE=PRIVATE/'live';MODELS=ROOT/'models'
# model versions: save a retrained model as v2, change the word here, v1 stays as it was
VIEWS_VERSION=os.environ.get('VIEWS_VERSION','v1')
# Influencer Intel
CREATORS=PRIVATE/'creator_lists'/'creators_india.csv'
INTEL=LIVE/'influencer_intel';VIEWS_NOW=INTEL/'now';VIDEO_VECTORS=INTEL/'video_vectors.npy';SPONSORED_EFFECT=INTEL/'sponsored_effect_by_creator.csv';SHORTS_FORECAST=INTEL/'shorts_forecast.csv'
VIEWS_MODEL=MODELS/'influencer_intel'/VIEWS_VERSION;VIEWS_RANGE=VIEWS_MODEL/'range.json'
# Trend Scout
TRENDS=LIVE/'trend_scout';VIDEO_TITLES=TRENDS/'video_titles.pkl';VIDEO_CATEGORIES=TRENDS/'video_category_probs.npy';CATEGORY_TRENDS=TRENDS/'category_trends_now.csv'
# Campaign Auditor
AUDITOR=LIVE/'campaign_auditor'
# Planner and prices
PLANNER=LIVE/'planner';MOOD_YEAR=PLANNER/'mood_past_year.csv';SHORTS_TOPICS=PLANNER/'shorts_topics.csv';SHORTS_ENGAGEMENT=PLANNER/'shorts_engagement.csv'
PRICE_SETTINGS=Path(__file__).resolve().parent/'pricing'/'price_settings.json'
# Co-pilot: which language model answers. Another one = a new file in copilot/providers and a change of these words in .env
LLM_PROVIDER=os.environ.get('LLM_PROVIDER') or 'groq';LLM_MODEL=os.environ.get('LLM_MODEL') or 'openai/gpt-oss-120b'
LLM_WAIT=float(os.environ.get('LLM_WAIT') or 20)  # longest wait, in seconds, when the free plan says 'too many requests'
PLAN_DATE=os.environ.get('PLAN_DATE') or '2026-12-28'  # the day we plan from. The brief allows a past date; our data was read on 27 Dec 2026
CHATS=PRIVATE/'chats'
WEB_ORIGINS=[x.strip() for x in (os.environ.get('WEB_ORIGINS') or 'http://localhost:3000').split(',') if x.strip()]
# keys, only ever read from .env or the computer's own settings
GROQ_API_KEY=os.environ.get('GROQ_API_KEY','');YOUTUBE_API_KEY=os.environ.get('YOUTUBE_API_KEY','')
