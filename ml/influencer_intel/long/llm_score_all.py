import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('views_long',__file__)
import pandas as pd,numpy as np
f=lambda s:float(s[:-1])*{'k':1e3,'M':1e6}[s[-1]] if s[-1] in 'kM' else float(s)
g=pd.concat([pd.read_csv(x,sep=' ',header=None,names=['row','g','eng'],dtype=str) for x in('g1.txt','g2.txt')]);g['g']=g.g.map(f);g['eng']=g.eng.astype(float)/100;g['row']=g.row.astype(int)
k=pd.concat([pd.read_csv('llm_key1.csv'),pd.read_csv('llm_key2.csv')]).merge(g,on='row',validate='1:1');assert len(k)==250 and k.creator_id.nunique()==250
P=pd.read_csv('oct/predictions.csv');P=P[P.next_videos==5];r=np.random.default_rng(0);out=[]
for t,c in(('views','g'),('engagement','eng')):
  for nm,q in(('first 100',k[k.row<=100]),('second 150',k[k.row>100]),('all 250',k)):
    x=q.merge(P[P.target==t],on='creator_id');a=np.log(x.actual);n=len(x);i=r.integers(0,n,(5000,n));C={'model':'predicted','llm':c,'avg':'recent_average10'}
    E={m:np.abs(a-np.log(x[v])).values for m,v in C.items()};S={m:round(float(np.median(np.abs(x[v]/x.actual-1))),3) for m,v in C.items()};W={m:round(float((E[m]<np.log(2)).mean()),2) for m in C}
    ci=lambda b:np.quantile(1-E['model'][i].mean(1)/E[b][i].mean(1),[.025,.975]).round(3).tolist()
    d=dict(target=t,sample=nm,n=n,err={m:round(float(e.mean()),3) for m,e in E.items()},typical_miss=S,within2x=W,vs_llm=[round(float(1-E['model'].mean()/E['llm'].mean()),3)]+ci('llm'),vs_avg=[round(float(1-E['model'].mean()/E['avg'].mean()),3)]+ci('avg'));print(d);out.append(d)
import json;json.dump(out,open('results_llm.json','w'),indent=1)
