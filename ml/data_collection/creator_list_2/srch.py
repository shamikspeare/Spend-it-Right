import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import api,json,os,sys
from concurrent.futures import ThreadPoolExecutor
from gap import *
known=set(pd.read_csv(D+'creators.csv').channel_id)|set(r.channel_id)
for f in('nc.jsonl','sball.jsonl'):
    for l in open(paths.work('collect')+''+f):known.add(json.loads(l)['id'])
# order is 'v' video / 'c' channel
Q=[('GA','v','hi','gta 5 gameplay hindi'),('GA','v','hi','horror game hindi gameplay'),('GA','v','hi','minecraft survival series hindi'),('GA','v','ta','tamil gameplay'),('GA','v','te','telugu gaming'),('GA','v','ml','malayalam gameplay'),('GA','v','hi','free fire gameplay hindi'),
('HE','v','hi','home workout fat loss hindi'),('HE','v','hi','doctor diabetes diet hindi'),('HE','v','ta','yoga weight loss tamil'),('HE','v','hi','bodybuilding diet india'),('HE','c','hi','yoga fitness health india'),('HE','c','hi','health tips ayurveda hindi'),
('TR','v','hi','solo travel vlog hindi'),('TR','v','ta','travel vlog tamil'),('TR','v','ml','malayalam travel vlog'),('TR','c','hi','travel vlogger india'),('TR','c','hi','moto vlogger india'),
('TE','v','hi','smartphone camera comparison hindi'),('TE','v','ta','tamil tech review'),('FO','v','hi','street food india vlog'),('FI','v','hi','mutual fund sip hindi'),
('BE','c','hi','beauty tips makeup india'),('BE','c','hi','makeup artist hindi'),('BE','v','hi','fashion haul makeup hindi'),('EN','v','hi','stand up comedy hindi new'),('EN','v','hi','funny roast reaction hindi')]
def s(q):
    p=dict(part='snippet',q=q[3],regionCode='IN',relevanceLanguage=q[2],maxResults=50)
    p.update(dict(type='video',videoDuration='medium',publishedAfter='2025-12-01T00:00:00Z') if q[1]=='v' else dict(type='channel'))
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
