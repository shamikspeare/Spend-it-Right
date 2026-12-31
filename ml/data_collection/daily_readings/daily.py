import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
# daily hype reading: list new long uploads, re-read stats of long videos under 35 days old
import api,json,csv,os,sys,glob,time,datetime as dt,gzip,subprocess
from concurrent.futures import ThreadPoolExecutor
D=f'{paths.CREATOR_LISTS}';S=paths.work('collect')+'readings/';os.makedirs(S,exist_ok=True)
day=time.strftime('%Y-%m-%d');now=dt.datetime.now(dt.timezone.utc)
P=f"{paths.work('planner_tests')}pubs.json"  # video_id -> [channel, published]
pub=json.load(open(P)) if os.path.exists(P) else (json.load(open(S+'pubs.json')) if os.path.exists(S+'pubs.json') else None)
if pub is None:
    C=json.load(open(f"{paths.work('planner_tests')}cnt.json"));pub={v[0]:[c,v[1]] for c,s in C.items() for v in s['v']}
ch=[x['channel_id'] for x in csv.DictReader(open(D+'creators_india.csv')) if x.get('meets_minimum')=='yes'];old=len(pub);bad=[]
def f(c):
    try:return c,api.get('playlistItems',part='contentDetails',playlistId='UULF'+c[2:],maxResults=50).get('items',[])
    except (api.Quota,RuntimeError) as e:bad.append(str(e)[:80]);return c,[]
with ThreadPoolExecutor(16) as x:
    for c,its in x.map(f,ch):
        for i in its:
            k=i['contentDetails'];pub.setdefault(k['videoId'],[c,k.get('videoPublishedAt','')])
json.dump(pub,open(P,'w'));json.dump(pub,open(S+'pubs.json','w'))
cut=(now-dt.timedelta(days=35)).strftime('%Y-%m-%d');ks=set(ch)
ids=[v for v,(c,d) in pub.items() if (len(sys.argv)>1 or d[:10]>=cut) and c in ks]
json.dump(ids,open(f"{paths.work('planner_tests')}r_{day}.json",'w'));print('channels',len(ch),'list failures',len(bad),bad[:1],'new videos',len(pub)-old,'to read',len(ids),'units',api.used,flush=True)
