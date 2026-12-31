"""Fresh test of a language model's guess. usage: make.py long|shorts. 250 creators never used in the earlier guess test; no names, ids or results in the sheet."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.use('influencer_intel/long')
paths.enter('llm_test',__file__)
import sys,os
kind=sys.argv[1];os.chdir(f"{paths.work('views_long')}" if kind=='long' else f"{paths.work('views_shorts')}");sys.path.insert(0,os.getcwd())
from lib import *
E=load('oct');T=E.D.max();t=E[(E.k==0)&E.N5_y.notna()&E.N5_eng.notna()&E.b_eng.notna()&E.er30.notna()]
seen=pd.read_csv(f'{paths.EVAL}test_set.csv').creator_id.head(5).tolist()
if kind=='long':seen+=pd.read_csv('llm_key1.csv').creator_id.tolist()+pd.read_csv('llm_key2.csv').creator_id.tolist()
P=pd.read_csv('oct/predictions.csv');P=P[P.next_videos==5];ok=set(P[P.target=='views'].creator_id)&set(P[P.target=='engagement'].creator_id)
pool=t[~t.creator_id.isin(seen)&t.creator_id.isin(ok)];t=pool.sample(min(250,len(pool)),random_state=2027).reset_index(drop=True);t[['creator_id']].assign(row=range(1,len(t)+1)).to_csv(f"{paths.work('llm_test')}key_{kind}.csv",index=False)
d=pd.read_pickle('oct/v.pkl');rng=np.random.default_rng(6);sw=(pd.Timestamp('2026-08-24')-pd.Timestamp('2021-12-27')).days;S=[.371,.287,.201,.093,0] if kind=='long' else [.388,.304,.238,.147,0]
def k(x):return '-' if not np.isfinite(x) else f'{x/1e6:.1f}M' if x>=1e6 else f'{x/1e3:.0f}k' if x>=1e4 else f'{x/1e3:.1f}k' if x>=1e3 else f'{x:.0f}'
L=[]
for i,r in t.iterrows():
    g=d[(d.creator_id==r.creator_id)&(d.t<T-7)].sort_values('t').tail(10);v=g.pub_views.values*np.exp(rng.normal(0,1,len(g))*np.interp(T-g.t.values,[7,10,14,21,30],S));o=g.t.values<sw;u=np.exp(r.N5_logUplan) if kind=='long' else 1
    vs=' '.join(map(k,v[o]))+' / '+' '.join(map(k,v[~o])) if kind=='long' else ' '.join(map(k,v));du=60 if kind=='long' else 1
    c=[i+1,r.niche,vs]+([round(u,1)] if kind=='long' else [])+[k(np.exp(r.med30)*u),k(np.exp(r.avg30)*u),k(np.exp(r.q1)*u),k(np.exp(r.yr1)*u),int(r.up30),f'{np.exp(r.dur30)/du:.0f}>{np.exp(r.dur30+r.N5_dur)/du:.0f}',f'{100*(np.exp(r.N5_toplift)-1):+.0f}%',round(100*np.exp(r.eng_avg10)/u,2)]
    L.append('|'.join(map(str,c)))
h='row|niche|last 10 videos, oldest first'+(' (before 24 Aug / after 24 Aug)|counting factor' if kind=='long' else '')+'|median of last 30|average of last 30|median 1-4 months ago|median of past year|uploads in last 30 days|usual length>length of next 5 ('+('minutes' if kind=='long' else 'seconds')+')|how their similar videos did vs their usual|likes+comments per 100 views, last 10'
open(f"{paths.work('llm_test')}{kind}.txt",'w').write('\n'.join([h]+L)+'\n');print(kind,len(pool),len(t));print(h);print('\n'.join(L[:4]))
