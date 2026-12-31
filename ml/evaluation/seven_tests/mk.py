import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('planner_tests',__file__)
import sys;sys.path.insert(0,f"{paths.work('planner_tests')}final")
from app.agents.trend_scout.category_tree import CATS;import pandas as pd,numpy as np
s=pd.read_pickle(f"{paths.work('planner_tests')}shorts_cat.pkl");info=pd.read_csv(f"{paths.work('planner_tests')}creators_india.csv").set_index('creator_id');O=f'{paths.PLANNER}'
z=s[(s.cat>=0)&(s.age_days<=730)].groupby(['creator_id','cat']).size().reset_index(name='shorts');z=z[z.shorts>=5];z['topic']=z.cat.map(lambda k:CATS[k][1]);z[['creator_id','topic','shorts']].to_csv(O+'shorts_topics.csv',index=False)
x=s[(s.age_days>=7)&(s.views>=100)&s.likes.notna()].sort_values('upload_date_ist').groupby('creator_id').tail(20);x=x.assign(r=np.log((x.likes+x.comments.fillna(0)+.5)/x.views));g=x.groupby('creator_id').r;m=g.median();ni=info.niche.reindex(m.index);b=m.groupby(ni).transform('median');pd.DataFrame(dict(shorts_engagement_rate=(100*np.exp(b+(m-b)*g.size()/(g.size()+5))).round(3))).to_csv(O+'shorts_engagement.csv')
m=pd.read_csv(f"{paths.work('planner_tests')}mood_now.csv").set_index('creator_id');m['cold']=(m.mood_rank<=.10)&(m.bad_videos_share>=.5);m.to_csv(O+'mood.csv');print(len(z),m.cold.sum())
