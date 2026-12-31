import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import api,json,os,sys
from concurrent.futures import ThreadPoolExecutor
from gap import *
known=set(pd.read_csv(D+'creators.csv').channel_id)|set(r.channel_id)
known|=set(json.load(open('s1_keep.json')))
for f in('nc.jsonl','sball.jsonl'):
    for l in open(paths.work('collect')+''+f):known.add(json.loads(l)['id'])
# order is 'v' video / 'c' channel
Q=[('BE','cv','hi','makeup tutorial hindi'),('BE','cv','hi','beauty tips hindi'),('BE','cv','hi','fashion style india'),('BE','cv','hi','mehndi hairstyle nail art'),('BE','cv','ta','beauty tips tamil'),
('TR','cv','hi','travel vlog india'),('TR','cv','hi','moto vlogger bike ride'),('TR','cv','hi','village tour ghumakkad'),('TR','cv','ml','travel vlog malayalam'),
('HE','cv','hi','yoga india'),('HE','cv','hi','gym fitness hindi'),('HE','cv','hi','gharelu nuskhe health'),
('TE','v','hi','ai tools tutorial hindi'),('TE','v','te','telugu tech review'),('EN','v','hi','comedy sketch hindi small channel'),('EN','v','hi','movie roast funny review hindi'),('EN','v','ta','tamil comedy skit'),('EN','v','hi','standup comedian open mic hindi')]
def s(q):
    p=dict(part='snippet',q=q[3],regionCode='IN',relevanceLanguage=q[2],maxResults=50)
    p.update(dict(type='video',videoDuration='medium',publishedAfter='2025-12-01T00:00:00Z') if q[1]=='v' else dict(type='channel',order='viewCount'))
    try:
        c=[i['snippet']['channelId'] for i in api.get('search',**p).get('items',[])];open('sraw.jsonl','a').write(json.dumps([q,c])+'\n');return q,c
    except (api.Quota,RuntimeError):return q,None
new={}
with ThreadPoolExecutor(4) as x:
    for q,c in x.map(s,Q):
        if c is None:print('quota',q);continue
        f=[k for k in dict.fromkeys(c) if k not in known and k not in new];print(q[0],q[3],len(set(c)),len(f))
        for k in f:new[k]=q[0]
L=list(new);out=[]
for i in range(0,len(L),50):out+=api.get('channels',part='snippet,statistics,topicDetails,contentDetails',id=','.join(L[i:i+50]),maxResults=50).get('items',[])
json.dump({i['id']:dict(i,q=new[i['id']]) for i in out},open(sys.argv[1],'w'))
g=[(new[i['id']],tier(int(i['statistics'].get('subscriberCount',0)))) for i in out if int(i['statistics'].get('subscriberCount',0))>=6e4 and i['snippet'].get('country') in(None,'IN')]
print(len(out),pd.Series(g).value_counts().sort_index().to_string(),api.used)
