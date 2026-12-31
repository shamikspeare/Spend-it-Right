import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
exec(open(paths.near(__file__)+'fetch.py').read().split("b=pd.read_csv")[0])
S={}
for f in ['nc.jsonl','sball.jsonl']:
    for l in open(f): j=json.loads(l); S.setdefault(j['id'],j)
pool=json.load(open('pool.json')); ncids={json.loads(l)['id'] for l in open('nc.jsonl')}
ind=[k for k in pool if S[k]['snippet'].get('country')=='IN' or (S[k]['snippet'].get('country') is None and k in ncids)]
intl=[k for k in pool if k not in set(ind) and S[k]['snippet'].get('country') not in ('PK','BD','NP','LK')]
# international preselection: cheap per-niche quota by YouTube topic tags, larger channels first is NOT wanted; random within tag
import random; random.seed(7)
TAG={'Gaming':'game','Tech':'Technology','Food':'Food','Travel':'Tourism','Health and fitness':'Physical_fitness|Health','Political commentary':'Politics','Beauty and fashion':'Fashion|beauty|Lifestyle_(sociology)','Finance and business':'Business','Education and science':'Knowledge','Entertainment and comedy':'Humour|Entertainment','Lifestyle and vlogs':'Lifestyle'}
pick=set()
for n,t in TAG.items():
    c=[k for k in intl if re.search(t,' '.join((S[k].get('topicDetails') or {}).get('topicCategories',[])))]
    random.shuffle(c); pick|=set(c[:300])
print('ind',len(ind),'intl',len(intl),'intl picked',len(pick))
json.dump({'ind':ind,'intl':sorted(pick)},open('sets.json','w'))
have={json.loads(l)['cid'] for l in open('nt.jsonl')}
c=duckdb.connect(); need=[k for k in ind+sorted(pick) if k not in have]
c.register('ids',pd.DataFrame({'channel_id':need}))
sb=c.sql("select channel_id,title,id from 'sponsorblock/p/*.parquet' join ids using(channel_id) where playlist_index<=20").df()
o=open('nt.jsonl','a')
for k,g in sb.groupby('channel_id'): o.write(json.dumps({'cid':k,'t':g.title.tolist(),'v':g.id.tolist()})+'\n'); have.add(k)
todo={k:S[k]['contentDetails']['relatedPlaylists'].get('uploads') for k in need if k not in have}
def one(kv):
    k,u=kv; r=get('playlistItems',part='snippet',playlistId=u,maxResults=20) if u else {}
    if r is not None: o.write(json.dumps({'cid':k,'t':[i['snippet']['title'] for i in r.get('items',[])],'v':[i['snippet']['resourceId']['videoId'] for i in r.get('items',[])]})+'\n')
with ThreadPoolExecutor(16) as ex: list(ex.map(one,todo.items()))
o.close(); print('api titles',len(todo),'units',used)
