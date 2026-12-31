import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('tmp',__file__)
import sys;sys.path.insert(0,f'{paths.PRICING}');import os;os.chdir(f'{paths.PRICING}')
import pandas as pd,numpy as np;from app.pricing.price_model import price,fame_score
from exact_mix_not_used import best_mix
c=pd.read_csv(f'{paths.CREATOR_LISTS}creators_india.csv').set_index('creator_id');R=[]
def greedy(o,cost,B,cap):
    left=B;p=[]
    for i in o:
        if cost[i]<=left and cost[i]<=cap and len(p)<20:left-=cost[i];p.append(i)
    return p
for f in('28sep','28oct'):
    P=pd.read_csv(f'{paths.EVAL}long_predictions_{f}.csv');P=P[(P.target=='views')&(P.next_videos==5)].join(c[['tier','subscribers','fame_score']],on='creator_id')
    P['price']=[price(n,v,None,'segment',tier=t,fame_score=None if s!=s else s)['usual'] for n,v,t,s in zip(P.niche,P.recent_median10,P.tier,P.fame_score)]
    for B in(6e5,1e6):
        for ni,g in P.groupby('niche'):
            for seed in range(6):
                k=np.exp(np.random.default_rng(seed).normal(0,.3 if seed else 0,len(g)));cost=g.price.values*k;a=g.actual.values;p=g.predicted.values;cap=.4*B
                top=greedy(np.argsort(-g.subscribers.values),cost,B,cap);gr=greedy(np.argsort(-p/cost),cost,B,cap)
                mx=np.where(best_mix(np.where(cost<=cap,p,1e-6),np.where(cost<=cap,cost,B*2),B)>0)[0];md=np.where(best_mix(np.where(cost<=cap,g.recent_median10.values,1e-6),np.where(cost<=cap,cost,B*2),B)>0)[0]
                R.append((f,B,ni,seed,*[a[x].sum() for x in(top,gr,mx,md)],*[len(x) for x in(top,gr,mx)],*[cost[x].sum()/B for x in(top,gr,mx)],p[mx].sum(),p[gr].sum()))
R=pd.DataFrame(R,columns='date B niche seed top greedy mix mixmed n_top n_greedy n_mix s_top s_greedy s_mix p_mix p_greedy'.split())
R['mix_top']=R.mix/R.top;R['greedy_top']=R.greedy/R.top;R['mix_greedy']=R.mix/R.greedy;R['mix_med']=R.mix/R.mixmed;R.to_csv('backtest.csv',index=False)
for nm,q in(('no noise',R[R.seed==0]),('noise',R[R.seed>0])):print(nm);print(q.groupby(['date','B']).agg(win_top=('mix_top',lambda v:(v>1).mean()),mix_top=('mix_top','median'),greedy_top=('greedy_top','median'),mix_greedy=('mix_greedy','median'),win_greedy=('mix_greedy',lambda v:(v>1).mean()),mix_med=('mix_med','median'),n_top=('n_top','median'),n_gr=('n_greedy','median'),n_mix=('n_mix','median'),sg=('s_greedy','median'),sm=('s_mix','median'),st=('s_top','median')).round(2).to_string())
print(R[R.seed==0].pivot_table(index='niche',columns=['date','B'],values='mix_top').round(2).to_string())
q=R[R.seed==0].groupby(['date','B'])[['top','greedy','mix','mixmed','p_mix']].sum();print((q.div(q.top,axis=0)).round(2))
