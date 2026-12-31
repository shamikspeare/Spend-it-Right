import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('views_long',__file__)
import pandas as pd,numpy as np
r=np.random.default_rng(0)
def rep(nm,o):
    for lab,q in(('all',o),('sponsored',o[o.v_paid==1])):
        V=['base','flag+gap','base+effect'];e=pd.DataFrame({v:(q.y-q[v]).abs() for v in V});S=e.groupby(q.creator_id.values).sum().values;i=r.integers(0,len(S),(3000,len(S)));S=S[i].sum(1)
        print(nm,lab,len(q),q.creator_id.nunique(),e.mean().round(4).to_dict(),'bias',{v:round(float((q.y-q[v]).mean()),3) for v in V},{v:(round(100*(1-e[v].mean()/e.base.mean()),2),*np.quantile(100*(1-S[:,z]/S[:,0]),[.025,.975]).round(2)) for z,v in enumerate(V) if z})
f=lambda x:pd.read_pickle(f'paid4_{x}.pkl')
o=pd.concat([f(x) for x in 'abc']);b=pd.concat([pd.read_pickle(f'paid2_{x}.pkl') for x in 'ab'])[['k','creator_id','j','base']];o=o.merge(b,on=['k','creator_id','j'],validate='1:1');o=o.drop_duplicates('vid')
O,S=f('oct'),f('sep')
for n,q in(('earlier',o),('28 Oct',O),('28 Sep',S),('both final',pd.concat([O,S]).drop_duplicates('vid'))):
    q=q.reset_index(drop=True);q['base+effect']=q.base+np.where(q.v_paid==1,q.p1-q.p0,0);rep(n,q)
O['eff']=O.p1-O.p0;g=O.groupby('creator_id').agg(niche=('niche','first'),eff=('eff','mean'),past=('v_pn','first'));g['pct']=(np.exp(g.eff)-1)*100
print(g.pct.describe(percentiles=[.1,.25,.5,.75,.9]).round(1).to_dict());print('5+ past',(g.past>=5).sum(),g[g.past>=5].pct.quantile([.1,.5,.9]).round(1).tolist());print(g.groupby(g.niche.astype(str)).pct.quantile([.1,.5,.9]).unstack().round(1).to_string())
g.reset_index().rename(columns={'past':'past_sponsored_videos','pct':'expected_sponsored_effect_pct'}).drop(columns='eff').to_csv('sponsored_effect_by_creator.csv',index=False,float_format='%.1f')
