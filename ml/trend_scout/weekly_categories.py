"""Step before category_trends.py: weekly history of the 49 categories, added to weekly.parquet. Same measures as topics.py; a video counts for its category when the sorter is over 50% sure."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('trends',__file__)
import os,numpy as np,pandas as pd;from app.agents.trend_scout.category_tree import CATS
FIRST,LAST='2022-01-03','2026-12-14'  # first and last complete week, both Mondays
d=pd.read_csv(paths.RAW+'indian_videos_5y.csv',usecols=['creator_id','upload_date_ist','views','usual_views_before','age_days','collected_at'],low_memory=False)
d['t']=(pd.to_datetime(d.collected_at,utc=True).dt.tz_localize(None)-pd.Timestamp('2021-12-27')).dt.total_seconds()/86400-d.age_days;d=d.sort_values(['creator_id','t']).reset_index(drop=True)
P=np.load(paths.config.VIDEO_CATEGORIES,mmap_mode='r');assert len(P)==len(d);d['cat']=np.where(P.max(1)>.5,P.argmax(1),-1)
u=pd.to_datetime(d.upload_date_ist);d['w']=u-pd.to_timedelta(u.dt.weekday,unit='D');weeks=pd.date_range(FIRST,LAST,freq='7D');d=d[(d.w>=FIRST)&(d.w<=LAST)]
tot=d.groupby('w').size().reindex(weeks);d['lift']=np.log((d.views+100)/(d.usual_views_before+100)).clip(-3,3);out=[]
for k,c in enumerate(CATS):
    s=d[d.cat==k];g=s.groupby('w');n=g.size().reindex(weeks,fill_value=0)
    out.append(pd.DataFrame({'kind':'cat','topic':c[1],'week':weeks,'uploads':n.values,'share':(n/tot*1000).values,'lift':g.lift.mean().reindex(weeks).values,'creators':s.creator_id.nunique()}))
o=pd.concat(out)
if os.path.exists('weekly.parquet'):w=pd.read_parquet('weekly.parquet');o=pd.concat([w[w.kind!='cat'],o])
o.to_parquet('weekly.parquet');print(o.groupby('kind').topic.nunique().to_dict())
