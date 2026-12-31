import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import api
from concurrent.futures import ThreadPoolExecutor
from gap import *
known=set(pd.read_csv(D+'creators.csv').channel_id)|set(r.channel_id)|set(json.load(open('res.json')))
Z=set()
for f in('nc.jsonl','sball.jsonl'):
    for l in open(paths.work('collect')+''+f):Z.add(json.loads(l)['id'])
def f(c):
    j=api.get('channelSections',part='snippet,contentDetails',channelId=c)
    return [k for i in j.get('items',[]) for k in i.get('contentDetails',{}).get('channels',[])]
with ThreadPoolExecutor(16) as x:S=[k for a in x.map(f,list(r.channel_id)) for k in a]
L=[c for c in dict.fromkeys(S) if c not in known and c not in Z];print('featured',len(set(S)),'new',len(L));A=[]
def g(b):return api.get('channels',part='snippet,statistics,topicDetails,contentDetails',id=','.join(b),maxResults=50).get('items',[])
with ThreadPoolExecutor(8) as x:A=[i for b in x.map(g,[L[i:i+50] for i in range(0,len(L),50)]) for i in b]
B={i['id']:i for i in A if int(i['statistics'].get('subscriberCount',0))>=6e4 and i['snippet'].get('country') in('IN',None)}
json.dump(B,open('res2.json','w'));t={c:tier(int(i['statistics']['subscriberCount'])) for c,i in B.items()}
print(len(A),len(B),collections.Counter(t.values()),api.used)
json.dump({c:M[k] for c,k in t.items() if k in('S+','A','C')},open('need5.json','w'))
