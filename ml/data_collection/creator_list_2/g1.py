import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
from gap import *
p=pd.crosstab(r[r.ok].niche,r[r.ok].tier)[list(TG)];print(p);print((pd.Series(TG)-p).clip(lower=0));print('fail by tier',r[~r.ok].tier.value_counts().to_dict(),'zero',(r.n==0).sum())
z=pd.read_pickle(paths.work('collect')+'z2.pkl');z=z[(z.subs>=60000)&~z.cid.isin(set(pd.read_csv(D+'creators.csv').channel_id)|set(r.channel_id))]
z['tier']=z.subs.map(tier);IL={'hi','ta','te','ml','mr','kn','or','pa','gu','bho','as'}
z['ind']=(z.country=='IN')|(z.country.isna()&z.lang.isin(IL))
q=z[z.ind&~z.org&~z.niche.isin(['Outside our niches','Political commentary','Unclear'])];print(len(z),'leftover',len(q));print(pd.crosstab(q.niche,q.tier));print(q.p.describe())
print(q[['name','niche','p','n2','tier','nvid']].sample(15,random_state=1).to_string())
q2=z[z.ind&z.org&~z.niche.isin(['Outside our niches','Political commentary'])];print('org-flagged',pd.crosstab(q2.niche,q2.tier))
