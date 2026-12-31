import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import pandas as pd,numpy as np,json,random,os,sys
z=pd.read_pickle('z3.pkl')
S={}
for f in ('sball.jsonl','nc.jsonl'):
    for l in open(f): j=json.loads(l); S[j['id']]=j
IL={'hi','ta','te','ml','bn','mr','kn','or','pa','gu','bho','as'}
z['indian']=(z.country=='IN')|(z.country.isna()&z.lang.isin(IL-{'bn'}))
z['lg']=z.lang.map(lambda x:'hi' if x in('hi','bho') else 'regional' if x in IL else 'other')
z['src']=z.cid.map(lambda k:S[k].get('src','sponsorblock'))
z['views']=z.cid.map(lambda k:int(S[k]['statistics'].get('viewCount',0)))
R=json.load(open('rev2.json')) if os.path.exists('rev2.json') else {}
for k,v in R.items(): z.loc[z.cid==k,['niche','p']]=[v,1.0]
ok=(z.subs>=60000)&~z.org&(z.nvid>=30)&(z.p>=.4)&~z.niche.isin(['Outside our niches','Unclear'])&~z.cid.isin([k for k,v in R.items() if v in('Outside our niches','Unclear')])
g=z[ok].copy(); rng=np.random.default_rng(3); g['r']=rng.random(len(g))
g=g.sort_values(['p','r'],ascending=False)
pick=[]
for n,h in g.groupby('niche'):
    i=h[h.indian]; hi=i[i.lg=='hi']; rg=i[i.lg=='regional']
    cap=240 if n!='Political commentary' else 120
    a=rg.head(cap//4); b=hi.head(cap-len(a)); 
    if len(b)<cap-len(a): a=rg.head(cap-len(b))
    o=h[~h.indian & (h.lg=='other') & ~h.country.isin(['PK','BD','NP','LK'])].head(60)
    pick+= [a,b,o]
p=pd.concat(pick); p.to_pickle('pick.pkl')
print(pd.crosstab(p.niche,[p.indian,p.lg],margins=True))
