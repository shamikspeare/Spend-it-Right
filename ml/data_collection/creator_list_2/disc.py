import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import api,json,csv,re,collections,requests
from concurrent.futures import ThreadPoolExecutor
r=requests.get(api.B+'search',params=paths.with_key(dict(part='snippet',q='minecraft survival series hindi',type='video',regionCode='IN',maxResults=50)));print('search status',r.status_code)
if r.ok:json.dump(r.json(),open('s0.json','w'))
from gap import *
C=json.load(open('cnt.json'))
V=[v[0] for c in r_ids for v in sorted(C.get(c,{}).get('v',[]),key=lambda v:v[1],reverse=True)[:12]] if (r_ids:=list(__import__('gap').r.channel_id)) else []
H=collections.defaultdict(set);U=collections.defaultdict(set)
def f(b):return api.get('videos',part='snippet',id=','.join(b),maxResults=50).get('items',[])
with ThreadPoolExecutor(12) as x:
    for its in x.map(f,[V[i:i+50] for i in range(0,len(V),50)]):
        for i in its:
            t=i['snippet']['description'];o=i['snippet']['channelId']
            for h in re.findall(r'youtube\.com/@([\w.\-]{3,30})',t,re.I):H[h.lower().rstrip('.')].add(o)
            for h in re.findall(r'youtube\.com/channel/(UC[\w-]{22})',t):U[h].add(o)
print('handles',len(H),'ids',len(U),'units',api.used)
json.dump([{k:sorted(v) for k,v in H.items()},{k:sorted(v) for k,v in U.items()}],open('links.json','w'))
