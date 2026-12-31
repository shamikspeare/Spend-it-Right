import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import pandas as pd,re,json,requests,time,os,sys,duckdb,urllib.parse as U
from concurrent.futures import ThreadPoolExecutor
B='https://www.googleapis.com/youtube/v3/'; used=0
def get(ep,**p):
    global used
    for k in range(5):
        try: r=requests.get(B+ep,params=paths.with_key(p),timeout=40)
        except requests.RequestException: time.sleep(2**k); continue
        used+=1
        if r.status_code==200: return r.json()
        if r.status_code==403 and 'quota' in r.text.lower(): raise SystemExit('QUOTA')
        if r.status_code==404: return {}
        time.sleep(2**k)
    return None
b=pd.read_csv(f'{paths.CREATOR_LISTS}soar_crm_creators.csv')
b['handle']=b.channel_url.map(lambda u:U.unquote(str(u))).str.extract(r'/(@[^/?]+)')[0]
c=duckdb.connect()
sb=c.sql("select lower(uploader_id) h,any_value(channel_id) cid from 'sponsorblock/v/*.parquet' where uploader_id is not null group by 1").df().set_index('h').cid
b['cid']=b.handle.str.lower().map(sb).fillna(b.channel_url.str.extract(r'/channel/(UC[\w-]{22})')[0])
P='snippet,statistics,topicDetails,brandingSettings,contentDetails'
out=open('ch.jsonl','a'); done=set()
if os.path.exists('ch.jsonl'): done={json.loads(l)['row'] for l in open('ch.jsonl')}
def save(i,it): out.write(json.dumps({'row':int(i),'item':it})+'\n'); out.flush()
k=b[b.cid.notna()&~b.index.isin(done)]
for s in range(0,len(k),50):
    g=k.iloc[s:s+50]; r=get('channels',part=P,id=','.join(g.cid),maxResults=50) or {}
    m={x['id']:x for x in r.get('items',[])}
    for i,cid in g.cid.items():
        if cid in m: save(i,m[cid])
done={json.loads(l)['row'] for l in open('ch.jsonl')}
def one(t):
    i,h=t; r=get('channels',part=P,forHandle=h)
    if r is not None: save(i,(r.get('items') or [None])[0])
with ThreadPoolExecutor(8) as ex: list(ex.map(one,[(i,h) for i,h in b.handle.items() if i not in done and isinstance(h,str)]))
rows=[json.loads(l) for l in open('ch.jsonl')]
print('rows',len(rows),'missing',sum(r['item'] is None for r in rows),'no handle/id',int((b.handle.isna()&b.cid.isna()).sum()),'units',used)
