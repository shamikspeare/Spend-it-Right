"""Makes the video files that may be shared (data/public/) from the private ones (data/private/raw/).
Removed: video id, creator id, title, tags, description length, exact day and hour, time of collection.
Changed: creators and videos get fresh random codes on every run (nothing links them back, no key is kept),
the day becomes the Monday of its week, views, likes, comments and length are rounded to 2 significant figures.
Run: python ml/data_collection/censor_videos.py"""
import sys
from pathlib import Path
import numpy as np,pandas as pd
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'backend'))
from app import config
RAW=config.PRIVATE/'raw'
OUT=config.PUBLIC;OUT.mkdir(parents=True,exist_ok=True)
FILES={'indian_videos_5y.csv':'videos_5y_public.csv.gz','indian_videos.csv':'videos_2y_public.csv.gz','indian_shorts.csv':'shorts_public.csv.gz'}
def two(s):
    x=pd.to_numeric(s,errors='coerce').astype(float);m=10.0**(np.floor(np.log10(x.where(x>0)))-1)
    return (x/m).round().mul(m).where(x>0,x).round().astype('Int64')
rng=np.random.default_rng()
d={k:pd.read_csv(RAW/k,low_memory=False) for k in FILES if (RAW/k).exists()}
ids=sorted(set().union(*[set(x.creator_id) for x in d.values()]))
code=dict(zip(ids,[f'Channel {i+1:04d}' for i in rng.permutation(len(ids))]))   # same code in all three files, unrelated to the codes in auditor_public.csv
for k,x in d.items():
    day=pd.to_datetime(x.upload_date_ist)
    o=pd.DataFrame(dict(creator=x.creator_id.map(code),niche=x.niche,size=x.tier,
        week_of=(day-pd.to_timedelta(day.dt.weekday,unit='D')).dt.strftime('%Y-%m-%d'),
        length_seconds=two(x.duration_sec),category=x.category,
        language=x.audio_language.astype('string').str.split('-').str[0],
        has_captions=x.has_captions,paid_promotion=x.paid_promotion,
        views=two(x.views),likes=two(x.likes),comments=two(x.comments),
        usual_views_before=two(x.usual_views_before),settled=x.settled))
    o=o.sample(frac=1,random_state=int(rng.integers(2**31))).sort_values(['creator','week_of'],kind='stable')
    o.to_csv(OUT/FILES[k],index=False,compression={'method':'gzip','mtime':0})
    print(FILES[k],len(o),'videos',o.creator.nunique(),'creators')
