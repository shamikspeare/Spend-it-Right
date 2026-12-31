import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import api
from concurrent.futures import ThreadPoolExecutor
from gap import *
known=set(pd.read_csv(D+'creators.csv').channel_id)|set(r.channel_id)
Z=set()
for f in('nc.jsonl','sball.jsonl'):
    for l in open(paths.work('collect')+''+f):Z.add(json.loads(l)['id'])
h,u=json.load(open('links.json'));P='snippet,statistics,topicDetails,contentDetails'
with ThreadPoolExecutor(16) as x:A=[i for j in x.map(lambda k:api.get('channels',part=P,forHandle='@'+k),h) for i in j.get('items',[])]
ch={}
def cat(c):
    tok=None
    for _ in range(4):
        p=dict(part='snippet',chart='mostPopular',regionCode='IN',maxResults=50)
        if c:p['videoCategoryId']=c
        if tok:p['pageToken']=tok
        j=api.get('videos',**p)
        for i in j.get('items',[]):ch[i['snippet']['channelId']]=1
        tok=j.get('nextPageToken')
        if not tok:break
def safe(c):
    try:cat(c)
    except RuntimeError:pass
with ThreadPoolExecutor(6) as x:list(x.map(safe,['0','1','17','19','20','22','23','24','26','27','28']))
L=[c for c in dict.fromkeys(list(u)+list(ch)) if c not in known and c not in Z]
for i in range(0,len(L),50):A+=api.get('channels',part=P,id=','.join(L[i:i+50]),maxResults=50).get('items',[])
B={i['id']:i for i in A if i['id'] not in known and i['id'] not in Z and int(i['statistics'].get('subscriberCount',0))>=6e4 and i['snippet'].get('country') in('IN',None)}
json.dump(B,open('res.json','w'));print('charts',len(ch),'new 60k+ IN/blank',len(B),collections.Counter((tier(int(i['statistics']['subscriberCount'])),i['snippet'].get('country')) for i in B.values()),api.used)
json.dump({c:M[tier(int(i['statistics']['subscriberCount']))] for c,i in B.items()},open('need4.json','w'))
