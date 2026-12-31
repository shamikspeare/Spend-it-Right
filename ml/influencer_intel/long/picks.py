"""Rs 10 lakh per niche, one post per creator, whole creators only. SIMULATED price = Rs 0.70 x recent median views (or average). Real result = the creator's real average over the next 5 videos."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('views_long',__file__)
import pandas as pd,numpy as np,sys,json
c=pd.read_csv(f'{paths.CREATOR_LISTS}creators_india.csv');sc=[x for x in c.columns if 'subscriber' in x.lower()][0];S=c.set_index('creator_id')[sc]
def buy(o,cost,act,B=1e6):
    left=B;v=0;n=0
    for i in o:
        if cost[i]<=left:left-=cost[i];v+=act[i];n+=1
    return v,B-left,n
R=[]
for dr in sys.argv[1:]:
    P=pd.read_csv(dr+'/predictions.csv');P=P[(P.target=='views')&(P.next_videos==5)].copy();P['subs']=P.creator_id.map(S);assert P.subs.notna().all()
    for pb in('recent_median10','recent_average10'):
        for nz in(0,.3):
          alt='recent_average10' if pb=='recent_median10' else 'recent_median10'
          if 1:
            for ni,g in P.groupby('niche'):
                g=g.reset_index(drop=True)
                for s in range(1 if nz==0 else 100):
                    r=np.random.default_rng(s);cost=(.7*g[pb]*np.exp(r.normal(0,nz,len(g)))).values;a=g.actual.values
                    o=np.argsort(-(g.predicted.values/cost));m=np.argsort(-g.subs.values);x=buy(o,cost,a);y=buy(m,cost,a);w=buy(np.argsort(-(g[alt].values/cost)),cost,a)
                    z=np.mean([(lambda t:t[0]/t[1])(buy(r.permutation(len(g)),cost,a)) for _ in range(100 if nz==0 else 5)])
                    R.append((dr,pb,nz,ni,s,x[0],y[0],x[1],y[1],x[2],y[2],z,w[0]))
R=pd.DataFrame(R,columns='date price noise niche seed ours top spent_o spent_t n_o n_t rand_vpr simple'.split());R['ratio']=R.ours/R.top;R['eff']=(R.ours/R.spent_o)/(R.top/R.spent_t);R['eff_rand']=(R.ours/R.spent_o)/R.rand_vpr
R['vs_simple']=R.ours/R.simple
print(R.groupby(['date','price','noise']).agg(win=('ratio',lambda v:(v>1).mean()),med=('ratio','median'),eff=('eff','median'),eff_rand=('eff_rand','median'),win_rand=('eff_rand',lambda v:(v>1).mean()),simple_med=('vs_simple','median'),simple_tot=('simple','sum'),tot=('ours','sum'),top=('top','sum')).assign(total_ratio=lambda t:t.tot/t.top,over_simple=lambda t:t.tot/t.simple_tot).round(2).to_string())
R.to_csv('picks_results.csv',index=False,float_format='%.5g')
