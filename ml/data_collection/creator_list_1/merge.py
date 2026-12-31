import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import json
# build unified candidate pool: nc.jsonl (Indian + searched) and sball.jsonl (all SponsorBlock)
seen={}
for f in ['nc.jsonl','sball.jsonl']:
    for l in open(f):
        j=json.loads(l); seen.setdefault(j['id'],j)
import pandas as pd
ex=set(pd.read_csv(f'{paths.CREATOR_LISTS}creators.csv').channel_id)
P=[j for k,j in seen.items() if k not in ex and int(j['statistics'].get('subscriberCount',0))>=60000 and not j['statistics'].get('hiddenSubscriberCount')]
IN=[j for j in P if j['snippet'].get('country')=='IN' or (j['snippet'].get('country') is None and j.get('src') in('chart','search','sponsorblock','edu') and j in P and j['id'] in {json.loads(l)['id'] for l in open('nc.jsonl')})]
print('pool',len(P),'indian-ish',len(IN))
json.dump([j['id'] for j in P],open('pool.json','w'))
