import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
exec(open(paths.near(__file__)+'fetch.py').read().split("b=pd.read_csv")[0])
c=duckdb.connect()
IND=('hi','ta','te','ml','kn','bn','mr','gu','pa','or','as','bho')
sb=c.sql(f"select channel_id cid, mode(split_part(language,'-',1)) lang from 'sponsorblock/v/*.parquet' where split_part(language,'-',1) in {IND} or language='en-IN' group by 1").df()
sbp=c.sql(r"select channel_id cid,count(*) n from 'sponsorblock/p/*.parquet' where playlist_index<=30 and regexp_matches(title,'[\x{0900}-\x{0D7F}]') group by 1 having count(*)>=4").df()
e=pd.read_csv(f"{paths.work('collect')}x/youtube_analytics_dataset.csv"); print(e.region.value_counts().to_dict())
ed=e[e.region.astype(str).str.upper().isin(['IN','INDIA'])].channel_id.dropna().unique()
pop=json.load(open('pop.json'))
ex=set(pd.read_csv(f'{paths.CREATOR_LISTS}creators.csv').channel_id)
src={}
for k in sb.cid: src.setdefault(k,'sponsorblock')
for k in sbp.cid: src.setdefault(k,'sponsorblock')
for k in ed: src.setdefault(k,'edu')
for k in pop: src.setdefault(k,'chart')
al={**dict(zip(sb.cid,sb.lang)),**{k:v[1] for k,v in pop.items() if v[1]}}
done={json.loads(l)['id'] for l in open('nc.jsonl')} if os.path.exists('nc.jsonl') else set()
todo=[k for k in src if isinstance(k,str) and k.startswith('UC') and k not in done and k not in ex]; print(len(src),'already',len(set(src)&ex),'todo',len(todo))
o=open('nc.jsonl','a')
def one(ch):
    r=get('channels',part='snippet,statistics,topicDetails,brandingSettings,contentDetails',id=','.join(ch),maxResults=50)
    return (r or {}).get('items',[])
with ThreadPoolExecutor(8) as x:
    for its in x.map(one,[todo[i:i+50] for i in range(0,len(todo),50)]):
        for i in its: i['src']=src[i['id']]; i['al']=al.get(i['id']); o.write(json.dumps(i)+'\n')
o.close(); L=[json.loads(l) for l in open('nc.jsonl')]
d=pd.DataFrame([dict(s=i['src'],c=i['snippet'].get('country'),n=int(i['statistics'].get('subscriberCount',0)),t=len(i['topicDetails'].get('topicCategories',[])) if i.get('topicDetails') else 0) for i in L])
g=d[(d.n>=60000)]; print(len(d),'60k+',len(g),'IN',(g.c=='IN').sum(),g.c.isna().sum()); print(pd.crosstab(g.s,g.c.where(g.c.isin(['IN','PK','BD','US','AE']),'other/none'))); print('units',used)
