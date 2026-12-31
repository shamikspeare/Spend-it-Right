import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('views_shorts',__file__)
import json,requests,time,pandas as pd
from concurrent.futures import ThreadPoolExecutor
d=pd.read_csv(f'{paths.RAW}indian_shorts.csv',usecols=['video_id','age_days']);ids=d[(d.age_days>=3)&(d.age_days<=40)].video_id.sample(frac=1,random_state=0).tolist();print(len(ids))
def g(b):
    for k in range(3):
        r=requests.get('https://www.googleapis.com/youtube/v3/videos',params=paths.with_key(dict(part='statistics',id=','.join(b),maxResults=50)),timeout=40)
        if r.status_code==200:
            t=time.time();return [(i['id'],int(i['statistics'].get('viewCount',-1)),t) for i in r.json()['items']]
        if r.status_code==403:return r.text[:150]
        time.sleep(2)
    return 'fail'
with ThreadPoolExecutor(8) as x:R=list(x.map(g,[ids[i:i+50] for i in range(0,len(ids),50)]))
bad=[r for r in R if isinstance(r,str)];print('calls',len(R),'bad',len(bad),bad[:1])
pd.DataFrame([z for r in R if not isinstance(r,str) for z in r],columns=['video_id','v2','t2']).to_csv('reread_28dec.csv',index=False)
