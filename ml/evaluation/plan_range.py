"""Does the 80% range for a whole plan hold about 8 times out of 10?
Rebuilds many small plans on 28 September and 28 October 2026 from our saved test predictions, adds up the real views and counts how often they land inside the range.
Prices here are a rough stand-in (a share of each creator's recent median views with noise); they only decide which creators sit together.
The two settings in backend/app/planner/plan_range.py (shared miss .1, upper cap 1.0 for long videos) were picked on these same dates, so this is not an untouched test.
From the project folder: python ml/evaluation/plan_range.py          the settings in use, a few seconds
                         python ml/evaluation/plan_range.py --all    every setting we compared"""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'backend'))
import numpy as np,pandas as pd
from app import config
Z=1.2816  # an 80% range is this many standard deviations each way
def load(kind,m):
    d=pd.read_csv(config.PRIVATE/'evaluation'/f'{kind}_predictions_28{m}.csv');d=d[(d.target=='views')&(d.next_videos==1)].reset_index(drop=True)
    return d.assign(p=np.maximum(d.recent_median10*(.7 if kind=='long' else .3),8000 if kind=='long' else 5000))
def pick(d,B,rng):
    p=(d.p*np.exp(rng.normal(0,.35,len(d)))).values;left=B;S=[]
    for i in (-(d.predicted.values/p)).argsort():
        if p[i]<=min(left,.4*B):S.append(i);left-=p[i]
        if len(S)>=15:break
    return S
def plans(kind,m):
    rng=np.random.default_rng(1);P=[]
    for _,g in load(kind,m).groupby('niche'):
        for B in(1e5,3e5,1e6):P+=[q for q in(g.iloc[pick(g,B,rng)] for _ in range(8)) if len(q)>1]
    return P
def score(P,rho,cap):
    rng=np.random.default_rng(0);below=above=0
    for q in P:
        v=q.predicted.values;z=rng.normal(size=(1200,1))*np.sqrt(rho)+rng.normal(size=(1200,len(q)))*np.sqrt(1-rho);sl=np.log(v/q.low.values)/Z;sh=np.minimum(np.log(q.high.values/v)/Z,cap)
        a,h=np.quantile((v*np.exp(np.where(z<0,z*sl,z*sh))).sum(1),[.1,.9]);y=q.actual.sum();below+=y<a;above+=y>h
    n=len(P);return dict(plans=n,holds=round(1-(below+above)/n,2),too_high=round(below/n,2),too_low=round(above/n,2))
if __name__=='__main__':
    every='--all' in sys.argv
    for kind in('long','shorts'):
        for m in('sep','oct'):
            P=plans(kind,m)
            for rho in((.1,.2,.3) if every else (.1,)):
                for cap in((.4,.6,.8,1.,9.) if every else (1. if kind=='long' else 9.,)):print(kind,'28',m,'| shared miss',rho,'| upper cap',cap if cap<9 else 'none','|',score(P,rho,cap),flush=True)
