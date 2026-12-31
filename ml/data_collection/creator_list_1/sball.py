import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
exec(open(paths.near(__file__)+'fetch.py').read().split("b=pd.read_csv")[0])
c=duckdb.connect()
allc=c.sql("select distinct channel_id from 'sponsorblock/p/*.parquet' where channel_id like 'UC%'").df().channel_id.tolist()
K=set(json.loads(l)['id'] for l in open('nc.jsonl'))|set(pd.read_csv(f'{paths.CREATOR_LISTS}creators.csv').channel_id)
if os.path.exists('sball.jsonl'): K|={json.loads(l)['id'] for l in open('sball.jsonl')}
todo=[k for k in allc if k not in K][:15000]; print('todo',len(todo))
o=open('sball.jsonl','a'); n=0
try:
    for i in range(0,len(todo),50):
        r=get('channels',part='snippet,statistics,topicDetails,contentDetails',id=','.join(todo[i:i+50]),maxResults=50)
        for it in (r or {}).get('items',[]): o.write(json.dumps(it)+'\n'); n+=1
except SystemExit as e: print(e)
o.close(); L=[json.loads(l) for l in open('sball.jsonl')]
g=[i for i in L if int(i['statistics'].get('subscriberCount',0))>=60000]
print('fetched',n,'units',used,'60k+',len(g),'IN',sum(i['snippet'].get('country')=='IN' for i in g))
