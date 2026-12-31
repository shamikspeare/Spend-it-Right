import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('tmp',__file__)
import sys;sys.path.insert(0,f'{paths.PRICING}');import os;os.chdir(f'{paths.PRICING}')
import pandas as pd,numpy as np;from app.pricing.price_model import price
c=pd.read_csv(f'{paths.CREATOR_LISTS}creators_india.csv').set_index('creator_id');R=[]
def buy(o,cost,B):
    left=B;p=[]
    for i in o:
        if cost[i]<=left and cost[i]<=.4*B and len(p)<20:left-=cost[i];p.append(i)
    return p
for f in('28sep','28oct'):
    P=pd.read_csv(f'{paths.EVAL}shorts_predictions_{f}.csv');P=P[(P.target=='views')&(P.next_videos==5)].join(c[['tier','subscribers','fame_score']],on='creator_id')
    P['price']=[price(n,None,v,'youtube_short',tier=t,fame_score=None if s!=s else s)['usual'] for n,v,t,s in zip(P.niche,P.recent_median10,P.tier,P.fame_score)]
    for B in(2e5,6e5,1e6):
        for ni,g in P.groupby('niche'):
            C=g.price.values;a=g.actual.values;x=buy(np.argsort(-g.predicted.values/C),C,B);y=buy(np.argsort(-g.subscribers.values),C,B);R.append((f,B,ni,len(g),a[x].sum()/a[y].sum(),len(x),len(y),C[x].sum()/B,C[y].sum()/B,(a[x].sum()/C[x].sum())/(a[y].sum()/C[y].sum())))
R=pd.DataFrame(R,columns='date B niche n ratio n1 n2 s1 s2 eff'.split());R.to_csv(f"{paths.work('tmp')}backtest_shorts.csv",index=False);print(R.groupby(['date','B']).agg(wins=('ratio',lambda v:(v>1).sum()),med=('ratio','median'),eff=('eff','median'),effw=('eff',lambda v:(v>1).sum()),n1=('n1','median'),n2=('n2','median'),s1=('s1','median'),s2=('s2','median')).round(2).to_string());print((R.ratio>1).sum(),len(R),R.ratio.median(),(R.eff>1).sum(),R.eff.median())
