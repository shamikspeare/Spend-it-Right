"""Top comments (YouTube's own 'Top comments' order) on up to 6 long videos per creator, one for every 2 months of the past year. No commenter names or ids are kept. Resumable; stops when the day's quota is used."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('planner_tests',__file__)
import pandas as pd,numpy as np,requests,json,os,threading,concurrent.futures as cf
O=f"{paths.work('planner_tests')}top/top.jsonl";v=pd.read_csv(f"{paths.work('planner_tests')}indian_videos_5y.csv",usecols=['video_id','creator_id','age_days','views','comments','upload_date_ist'])
v=v[(v.age_days>=7)&(v.age_days<=372)&(v.comments.fillna(0)>=5)];v['w']=((v.age_days-7)//61).clip(upper=5).astype(int)
# a typical video of that window: 20+ comments if possible, views closest to the creator's usual
v['gap']=(np.log(v.views+1)-np.log(v.views+1).groupby(v.creator_id).transform('median')).abs()+5*(v.comments<20);s=v.sort_values('gap').groupby(['creator_id','w']).head(1).sort_values(['w','creator_id'])
s.to_csv(f"{paths.work('planner_tests')}top/videos.csv",index=False);done={json.loads(l)['v'] for l in open(O)} if os.path.exists(O) else set();stop=threading.Event();L=threading.local()
def f(r):
    if stop.is_set():return
    if not hasattr(L,'s'):L.s=requests.Session()
    for _ in range(3):
        try:x=L.s.get('https://www.googleapis.com/youtube/v3/commentThreads',params=paths.with_key(dict(part='snippet',videoId=r.video_id,maxResults=100,order='relevance',textFormat='plainText')),timeout=30);j=x.json()
        except Exception:continue
        if x.status_code==200:
            return dict(v=r.video_id,c=r.creator_id,w=r.w,u=r.upload_date_ist,k=[[t['snippet']['topLevelComment']['snippet']['publishedAt'],t['snippet']['topLevelComment']['snippet'].get('likeCount',0),t['snippet']['topLevelComment']['snippet']['textDisplay'][:400]] for t in j.get('items',[])])
        e=(j.get('error',{}).get('errors') or [{}])[0].get('reason','')
        if 'uota' in e:stop.set();print('QUOTA',e);return
        if e in('commentsDisabled','videoNotFound'):return dict(v=r.video_id,c=r.creator_id,w=r.w,u=r.upload_date_ist,k=[],e=e)
todo=[r for r in s.itertuples() if r.video_id not in done];print('videos',len(s),'creators',s.creator_id.nunique(),'todo',len(todo),flush=True);n=0
with cf.ThreadPoolExecutor(16) as p,open(O,'a') as o:
    for d in p.map(f,todo):
        if d:o.write(json.dumps(d,ensure_ascii=False)+'\n');n+=1
print('done',n)
