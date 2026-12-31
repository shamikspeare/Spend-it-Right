import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('categories',__file__)
import sys;sys.path.insert(0,f"{paths.work('categories')}")
import pandas as pd,numpy as np;from app.agents.trend_scout.category_tree import CATS
exec(open(paths.near(__file__)+'hand.py').read().split('d=pd')[0])
d=pd.read_pickle(f"{paths.work('categories')}d.pkl");Q=np.load(f"{paths.work('categories')}Q.npy").astype('float64');cid=d.creator_id.astype('category').cat.codes.values;K=Q.shape[1]
ix=d.sample(150,random_state=77).index.values;H={int(x.split(':')[0]):[int(q) for q in x.split(':')[1].split('/')] for x in L.split(';')}
def ev(P):
    a=P.argmax(1);return np.mean([a[ix[n]] in v for n,v in H.items()]).round(3),np.mean([CATS[a[ix[n]]][0] in [CATS[q][0] for q in v] for n,v in H.items()]).round(3)
prior=np.bincount(Q.argmax(1),minlength=K)/len(Q);n=np.bincount(cid)
print('base',ev(Q))
for a in(.3,.5,.7,1):
    P=Q.copy()
    for it in range(3):
        m=np.zeros((cid.max()+1,K));np.add.at(m,cid,P);m=(m+5*prior)/(n[:,None]+5);P=Q*(m[cid]/prior)**0*(m[cid]**a);P/=P.sum(1,keepdims=True)
    print('creator prior',a,ev(P))
    if a==.7:np.save(f"{paths.work('categories')}P.npy",P.astype('float32'))
