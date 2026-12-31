import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('comments',__file__)
# Latest 5 normal + latest 3 sponsored long videos per creator, up to 100 newest top-level comments each. No commenter names or ids kept.
import pandas as pd,requests,json,gzip,hashlib,os,sys,concurrent.futures as cf,threading
D=f'{paths.CREATOR_LISTS}';O=f"{paths.work('planner_tests')}comments.jsonl"
v=pd.read_csv(paths.RAW+'indian_videos.csv',usecols=['video_id','creator_id','upload_date_ist','upload_hour_ist','paid_promotion','age_days','comments'])
v=v[(v.age_days>=7)&(v.comments.fillna(0)>0)].sort_values(['upload_date_ist','upload_hour_ist'])
s=pd.concat([v[~v.paid_promotion].groupby('creator_id').tail(5),v[v.paid_promotion].groupby('creator_id').tail(3)])
s.to_csv(paths.work('comments')+'comment_videos.csv',index=False)
salt=os.urandom(16);stop=threading.Event();L=threading.local()
done={json.loads(l)['v'] for l in open(O)} if os.path.exists(O) else set()
def f(r):
    if stop.is_set(): return None
    if not hasattr(L,'s'): L.s=requests.Session()
    for i in range(3):
        try:
            x=L.s.get('https://www.googleapis.com/youtube/v3/commentThreads',params=paths.with_key(dict(part='snippet',videoId=r.video_id,maxResults=100,order='time',textFormat='plainText')),timeout=30);j=x.json()
        except Exception: continue
        if x.status_code==200:
            o=[]
            for t in j.get('items',[]):
                c=t['snippet']['topLevelComment']['snippet'];a=c.get('authorChannelId',{}).get('value','')
                o.append([hashlib.sha256(salt+a.encode()).hexdigest()[:10],c['publishedAt'],c.get('likeCount',0),t['snippet'].get('totalReplyCount',0),c['textDisplay']])
            return dict(v=r.video_id,c=r.creator_id,p=bool(r.paid_promotion),k=o)
        e=(j.get('error',{}).get('errors') or [{}])[0].get('reason','')
        if 'uota' in e: stop.set();print('QUOTA');return None
        if e in('commentsDisabled','videoNotFound'): return dict(v=r.video_id,c=r.creator_id,p=bool(r.paid_promotion),k=[],e=e)
    return dict(v=r.video_id,c=r.creator_id,p=bool(r.paid_promotion),k=[],e=f'{x.status_code} {e}') if 'x' in dir() else None
todo=[r for r in s.itertuples() if r.video_id not in done]
print(len(s),s.paid_promotion.sum(),len(todo),flush=True)
with cf.ThreadPoolExecutor(20) as p,open(O,'a') as o:
    for d in p.map(f,todo):
        if d: o.write(json.dumps(d,ensure_ascii=False)+'\n')
