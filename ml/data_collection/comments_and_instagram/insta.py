import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('comments',__file__)
import pandas as pd,requests,json,re,concurrent.futures as cf
c=pd.read_csv(f'{paths.CREATOR_LISTS}creators_india.csv');h=c.instagram_handle.dropna().astype(str).str.strip().str.lstrip('@').unique()
def f(x):
    for i in range(3):
        try:
            r=requests.post('https://google.serper.dev/search',json={'q':f'{x} instagram followers','gl':'in'},timeout=40)
            if r.status_code==200: return x,r.json()
            e=r.status_code
        except Exception as ex: e=repr(ex)[:80]
    return x,{'error':str(e)}
import os
P=f"{paths.work('planner_tests')}serp.jsonl"
done={json.loads(l)['h'] for l in open(P)} if os.path.exists(P) else set()
with cf.ThreadPoolExecutor(5) as p,open(P,'a') as o:
    for x,j in p.map(f,[x for x in h if x not in done]):
        if 'error' in j: print(x,j); continue
        o.write(json.dumps({'h':x,'j':j})+'\n')
print(len(h))
