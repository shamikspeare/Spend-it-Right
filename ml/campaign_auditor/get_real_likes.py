"""Likes by real people with the Return YouTube Dislike add-on (returnyoutubedislike.com; free with a link back; 100 a minute, 10,000 a day).
8 random videos per creator: 3 of the latest 15, 3 of the next 25, 2 older. Only video ids are sent. Can be stopped and started again."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('campaign_auditor',__file__)
import pandas as pd,numpy as np,requests,time,os,csv,sys
from detector import load,C
O=C+'real_likes.csv';v=load();v=v[v.likes.notna()].copy();r=np.random.default_rng(3);v['z']=r.random(len(v));v['b']=np.where(v.k<15,0,np.where(v.k<40,1,2))
v=v.sort_values('z');v['j']=v.groupby(['creator_id','b']).cumcount();v=v[v.j<v.b.map({0:3,1:3,2:2})].sort_values(['j','b','z'])
T=[i for i in v.video_id if i not in done]
new=not os.path.exists(O);f=open(O,'a',buffering=1);w=csv.writer(f)
if new: w.writerow(['video_id','raw_likes','raw_dislikes','ryd_likes','ryd_views','created','dislikes'])
S=requests.Session();bad=0;t=time.time()
for i in T:
    t+=.625
    try: q=S.get('https://returnyoutubedislikeapi.com/votes',params={'videoId':i},timeout=20)
    except requests.RequestException: bad+=1;time.sleep(5);continue
    if q.status_code==429: bad+=1;print('told to slow down',q.headers.get('retry-after'),flush=True);time.sleep(60);t=time.time();
    elif q.ok: j=q.json();w.writerow([i]+[j.get(k) for k in('rawLikes','rawDislikes','likes','viewCount','dateCreated','dislikes')]);bad=0
    elif q.status_code!=404: bad+=1
    if bad>8: print('stopping',q.status_code);break
    time.sleep(max(0,t-time.time()))
print('finished',flush=True)
