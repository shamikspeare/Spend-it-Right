import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
exec(open(paths.near(__file__)+'fetch.py').read().split("b=pd.read_csv")[0])
L=[json.loads(l) for l in open('nc.jsonl')]
L=[i for i in L if int(i['statistics'].get('subscriberCount',0))>=60000 and i['snippet'].get('country') in ('IN',None)]
have={json.loads(l)['cid'] for l in open('nt.jsonl')} if os.path.exists('nt.jsonl') else set()
ids=pd.DataFrame({'channel_id':[i['id'] for i in L if i['id'] not in have]}); c=duckdb.connect(); c.register('ids',ids)
sb=c.sql("select channel_id,title,id,duration from 'sponsorblock/p/*.parquet' join ids using(channel_id) where playlist_index<=20").df()
o=open('nt.jsonl','a')
for k,g in sb.groupby('channel_id'): o.write(json.dumps({'cid':k,'t':g.title.tolist(),'v':g.id.tolist()})+'\n'); have.add(k)
todo={i['id']:i['contentDetails']['relatedPlaylists'].get('uploads') for i in L if i['id'] not in have}
def one(kv):
    k,u=kv; r=get('playlistItems',part='snippet',playlistId=u,maxResults=20) if u else {}
    if r is not None: o.write(json.dumps({'cid':k,'t':[i['snippet']['title'] for i in r.get('items',[])],'v':[i['snippet']['resourceId']['videoId'] for i in r.get('items',[])]})+'\n')
with ThreadPoolExecutor(16) as ex: list(ex.map(one,todo.items()))
o.close(); print(len(L),'todo',len(todo),'units',used)
