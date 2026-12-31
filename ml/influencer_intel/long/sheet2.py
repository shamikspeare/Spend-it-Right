import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('views_long',__file__)
from lib import *
E=load('oct');T=E.D.max();t=E[(E.k==0)&E.N5_y.notna()&E.N5_eng.notna()&E.b_eng.notna()&E.er30.notna()]
seen=pd.read_csv(f'{paths.EVAL}test_set.csv').creator_id.head(5).tolist()
t=t[~t.creator_id.isin(seen+pd.read_csv('llm_key.csv').creator_id.tolist())].sample(150,random_state=78).reset_index(drop=True);t[['creator_id']].assign(row=range(101,251)).to_csv('llm_key2.csv',index=False)
d=pd.read_pickle('oct/v.pkl');rng=np.random.default_rng(5);sw=(pd.Timestamp('2026-08-24')-pd.Timestamp('2021-12-27')).days
def k(x):return '-' if not np.isfinite(x) else f'{x/1e6:.1f}M' if x>=1e6 else f'{x/1e3:.0f}k' if x>=1e4 else f'{x/1e3:.1f}k' if x>=1e3 else f'{x:.0f}'
L=['row|niche|last 10 videos (old count / new count)|uplift|median30 now-scale|avg30 now-scale|median past yr now-scale|ups 30d|min usual>planned|similar vids|eng% last10 now-scale']
for i,r in t.iterrows():
    g=d[(d.creator_id==r.creator_id)&(d.t<T-7)].sort_values('t').tail(10);a=T-g.t.values;v=g.pub_views.values*np.exp(rng.normal(0,1,len(g))*np.interp(a,[7,10,14,21,30],[.371,.287,.201,.093,0]));o=g.t.values<sw;u=np.exp(r.N5_logUplan)
    L.append('|'.join(map(str,[i+101,str(r.niche)[:6],' '.join(map(k,v[o]))+' / '+' '.join(map(k,v[~o])),round(u,1),k(np.exp(r.med30)*u),k(np.exp(r.avg30)*u),k(np.exp(r.yr1)*u),int(r.up30),f'{np.exp(r.dur30)/60:.0f}>{np.exp(r.dur30+r.N5_dur)/60:.0f}',f'{100*(np.exp(r.N5_toplift)-1):+.0f}%',round(100*np.exp(r.eng_avg10)/u,2)])))
print('\n'.join(L));open('llm_sheet2.txt','w').write('\n'.join(L))
