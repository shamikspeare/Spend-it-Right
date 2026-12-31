"""The one final test: plant fakes into random normal creators, rerun everything, count how many are caught."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.use('campaign_auditor')
paths.enter('campaign_auditor',__file__)
import pandas as pd,numpy as np,checks,score,copy_paste,json,gzip,sys,datetime as dt
base=pd.read_csv(paths.AUDITOR+'number_checks.csv').set_index('creator_id');normal=base.index[base.numbers=='looks normal'];V=checks.load();ret=checks.returning();rng=np.random.default_rng(7);out=[]
def some(g,s): return g.isin(s)
def views_some(v,s):
    m=v.creator_id.isin(s)&(rng.random(len(v))<.4);v.loc[m,'views']=(v.views[m]*rng.uniform(3,8,m.sum())).round();return v
def views_all(v,s): m=v.creator_id.isin(s);v.loc[m,'views']*=4;return v
def views_late(v,s):
    m=v.creator_id.isin(s)&(v.groupby('creator_id').cumcount(ascending=False)<15);v.loc[m,'views']*=4;return v
def likes(v,s): m=v.creator_id.isin(s);v.loc[m,'likes']=(v.likes[m]*5).clip(upper=v.views[m]*.5).round();return v
def subs(v,s): m=v.creator_id.isin(s);v.loc[m,'subscribers']*=8;return v
for name,f in(('Views x3-8 on 40% of videos',views_some),('Views x4 on every video',views_all),('Views x4 on the last 15 videos',views_late),('Likes x5 on every video',likes),('Subscribers x8',subs)):
    s=rng.choice(normal,60,replace=False);v=checks.expected(f(V.copy(),s));d=pd.DataFrame({c:checks.creator(g) for c,g in v.groupby('creator_id')}).T;d.index.name='creator_id'
    for k in d.columns.difference(['niche','tier','shift_date']): d[k]=pd.to_numeric(d[k])
    d,_,_=score.score(d.join(ret));x=d.numbers.loc[s];o=d.numbers.drop(s).reindex(normal.difference(s))
    r=dict(fake=name,planted=60,flagged=int((x!='looks normal').sum()),held=int((x=='several odd signs').sum()),untouched_newly_flagged=f'{(o!="looks normal").mean():.1%}');out.append(r);print(r,flush=True)
L=[json.loads(l) for l in gzip.open(paths.work('comments')+'comments_2026-12-28.jsonl.gz','rt')];cp=pd.read_pickle(f"{paths.work('campaign_auditor')}cp.pkl");ok=cp.index[(cp.long_comments>=60)&(cp.copied_share<.1)&(cp.burst<.3)].intersection(normal);s=rng.choice(ok,60,replace=False);S=set(s)
pool=['this video is really very helpful for everyone','what a great content keep it up brother','amazing work i have never seen such a good video','you deserve millions of subscribers for this','best channel on youtube for this topic','i learned a lot from this video thank you so much','very informative video please make more like this','your hard work is clearly visible in this video']
for d in L:
    if d['c'] in S and len(d['k'])>=30:
        n=len(d['k']);t0=dt.datetime.fromisoformat(d['k'][n//2][1].replace('Z','+00:00'))
        for j in rng.choice(n,int(n*.35),replace=False): d['k'][j]=[f'x{rng.integers(1e9)}',(t0+dt.timedelta(seconds=int(rng.integers(500)))).strftime('%Y-%m-%dT%H:%M:%SZ'),0,0,str(rng.choice(pool))+rng.choice(['','!!',' 👍'])]
r=copy_paste.run([d for d in L if d['c'] in S]);c=(r.copied_share>=.1)&(r.burst>=.3);k=dict(fake='35% copied comments in one burst',planted=60,flagged=int(c.sum()),held=0,untouched_newly_flagged=f'{((cp.copied_share>=.1)&(cp.burst>=.3)).sum()} real');out.append(k);print(k)
pd.DataFrame(out).to_csv('test_planted.csv',index=False)
