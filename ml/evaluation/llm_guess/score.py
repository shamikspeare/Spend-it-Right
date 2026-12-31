import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('llm_test',__file__)
import pandas as pd,numpy as np,json
out=[];r=np.random.default_rng(0)
for kind,p in(('long',f"{paths.work('views_long')}"),('shorts',f"{paths.work('views_shorts')}")):
    g=pd.read_csv(f"{paths.work('llm_test')}{kind}_out.txt",sep=r'\s+',header=None,names=['row','g','eng']);k=pd.read_csv(f"{paths.work('llm_test')}key_{kind}.csv");assert sorted(g.row)==sorted(k.row) and (g.g>0).all() and (g.eng>0).all();g['eng']/=100;k=k.merge(g,on='row',validate='1:1')
    P=pd.read_csv(p+'oct/predictions.csv');P=P[P.next_videos==5]
    for t,c in(('views','g'),('engagement','eng')):
        x=k.merge(P[P.target==t],on='creator_id',validate='1:1');n=len(x);i=r.integers(0,n,(5000,n));C=dict(model='predicted',llm=c,avg='recent_average10',med='recent_median10');a=np.log(x.actual)
        E={m:np.abs(a-np.log(x[v])).values for m,v in C.items()};vs=lambda b,m='model':[round(float(q),3) for q in(1-E[m].mean()/E[b].mean(),*np.quantile(1-E[m][i].mean(1)/E[b][i].mean(1),[.025,.975]))]
        d=dict(kind=kind,target=t,n=n,error={m:round(float(e.mean()),3) for m,e in E.items()},typical_miss={m:round(float((x[v]/x.actual-1).abs().median()),3) for m,v in C.items()},within2x={m:round(float((E[m]<np.log(2)).mean()),2) for m in C},model_vs_llm=vs('llm'),model_vs_avg=vs('avg'),llm_vs_avg=vs('avg','llm'),llm_bias=round(float((a-np.log(x[c])).mean()),3),model_bias=round(float((a-np.log(x.predicted)).mean()),3));out.append(d);print(d)
json.dump(out,open(f"{paths.work('llm_test')}results_llm_separate.json",'w'),indent=1)
