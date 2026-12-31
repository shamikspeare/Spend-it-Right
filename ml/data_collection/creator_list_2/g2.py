import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
from gap import *
p=pd.crosstab(r[r.ok].niche,r[r.ok].tier)[list(TG)];G=(pd.Series(TG)-p).clip(lower=0)
z=pd.read_pickle(paths.work('collect')+'z2.pkl');z=z[(z.subs>=60000)&~z.cid.isin(set(pd.read_csv(D+'creators.csv').channel_id)|set(r.channel_id))]
z['tier']=z.subs.map(tier);IL={'hi','ta','te','ml','mr','kn','or','pa','gu','bho','as'}
z['ind']=(z.country=='IN')|(z.country.isna()&z.lang.isin(IL))
bad=lambda s:s in('Outside our niches','Political commentary','Unclear')
q=z[z.ind&~z.niche.map(bad)&((z.p>=.4)|(z.p2>=.3))]
def fits(x):return any(not bad(k) and G.loc[k,x.tier]>0 for k in ([x.niche]+([x.n2] if x.p2>=.2 else [])))
q=q[q.apply(fits,axis=1)];q=q[~q.org|q.niche.isin(['Gaming','Travel','Beauty and fashion','Health and fitness','Tech','Education and science'])]
q.to_pickle('q.pkl');print(len(q),pd.crosstab(q.niche,q.tier))
json.dump({c:M[t] for c,t in zip(q.cid,q.tier)},open('need2.json','w'))
