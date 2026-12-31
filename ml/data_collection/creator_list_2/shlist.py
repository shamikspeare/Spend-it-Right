import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import api,json
from concurrent.futures import ThreadPoolExecutor
from gap import *
CUT='2024-12-27'
def f(c):
    o=[];tok=None
    try:
        for _ in range(2):
            p=dict(part='contentDetails',playlistId='UUSH'+c[2:],maxResults=50)
            if tok:p['pageToken']=tok
            j=api.get('playlistItems',**p);k=[(i['contentDetails']['videoId'],i['contentDetails'].get('videoPublishedAt','')) for i in j.get('items',[])]
            o+=[v for v,d in k if d[:10]>=CUT];tok=j.get('nextPageToken')
            if not tok or (k and min(d or '9' for _,d in k)[:10]<CUT):break
        return c,o
    except (api.Quota,RuntimeError) as e:return c,None
S=dict()
with ThreadPoolExecutor(16) as x:
    for c,o in x.map(f,list(r[r.meets_minimum=='yes'].channel_id)):S[c]=o
bad=sum(o is None for o in S.values());ids=[v for o in S.values() if o for v in o]
json.dump(S,open('sh.json','w'));json.dump(list(dict.fromkeys(ids)),open('short_ids.json','w'));print('failed',bad,'none',sum(o==[] for o in S.values()),'ids',len(ids),api.used)
