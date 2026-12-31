import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
exec(open(paths.near(__file__)+'fetch.py').read().split("b=pd.read_csv")[0])
T={}
for l in open('nt.jsonl'): j=json.loads(l); T[j['cid']]=j
have={json.loads(l)['v'] for l in open('vl.jsonl')} if os.path.exists('vl.jsonl') else set()
ids=[v for j in T.values() for v in j['v'][:4] if v not in have]
o=open('vl.jsonl','a')
def one(ch): return (get('videos',part='snippet,contentDetails,topicDetails',id=','.join(ch),maxResults=50) or {}).get('items',[])
with ThreadPoolExecutor(8) as x:
    for its in x.map(one,[ids[i:i+50] for i in range(0,len(ids),50)]):
        for i in its: s=i['snippet']; o.write(json.dumps(dict(v=i['id'],c=s['channelId'],a=s.get('defaultAudioLanguage'),cat=s.get('categoryId'),d=i['contentDetails'].get('duration'),tags=(s.get('tags') or [])[:6]))+'\n')
o.close(); L=[json.loads(l) for l in open('vl.jsonl')]; print(len(L),'units',used); print(pd.Series([str(x['a']).split('-')[0] for x in L]).value_counts().head(20).to_dict())
