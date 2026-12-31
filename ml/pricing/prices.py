"""SIMULATED creator prices from published ranges. price of a 60-90 s segment = usual views (old counting) x base rate x niche factor x size factor."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('pricing',__file__)
import numpy as np,pandas as pd,os
P=f'{paths.CREATOR_LISTS}';OUT=f"{paths.work('pricing/v1')}" if os.path.isdir(f"{paths.work('pricing/v1')}") else os.path.expanduser(f"{paths.work('pricing/v1')}")
LOW,MID,HIGH=.50,.70,1.20;FLOOR=8000   # Rs per view; smallest fee for a segment
# niche evidence: midpoints of published ranges, each source on its own scale
S={'zapplr':{'Finance and business':1.6,'Tech':1.45,'Beauty and fashion':1.35,'Food':1.0,'Travel':1.0,'Lifestyle and vlogs':.9,'~Parenting':1.2},
'identitykit':{'Finance and business':3.0,'Tech':2.0,'Education and science':2.0,'Health and fitness':1.6,'Beauty and fashion':1.05,'Food':1.0,'Lifestyle and vlogs':.85,'Entertainment and comedy':.65},
'trueai':{'Finance and business':2.5,'Tech':1.5,'Education and science':1.0,'Gaming':.6,'Lifestyle and vlogs':.375,'Entertainment and comedy':.375},
'upgrowth':{'Beauty and fashion':1.6,'Lifestyle and vlogs':1.6,'Finance and business':1.9,'Health and fitness':1.0,'Gaming':1.0},
'kofluence':{'Finance and business':1.4,'Tech':1.4,'Lifestyle and vlogs':1.0},
'thoughtleaders':{'Finance and business':1.88,'Tech':1.14,'Education and science':1.06,'Beauty and fashion':2.73,'Food':1.61,'Gaming':.88,'Health and fitness':1.40,'Travel':1.12,'Lifestyle and vlogs':1.86,'Entertainment and comedy':1.02,'~Software':1.68,'~Automotive':1.20,'~Home':1.40,'~Sports':.88,'~News':.84}}
R=pd.DataFrame([(s,n,np.log(v)) for s,q in S.items() for n,v in q.items()],columns=['s','n','v'])
ss,nn=sorted(R.s.unique()),sorted(R.n.unique());A=np.zeros((len(R),len(ss)+len(nn)))
for i,(s,n) in enumerate(zip(R.s,R.n)):A[i,ss.index(s)]=1;A[i,len(ss)+nn.index(n)]=1
b=np.linalg.solve(A.T@A+np.diag([1e-6]*len(ss)+[.3]*len(nn)),A.T@R.v.values);eff=dict(zip(nn,b[len(ss):]));off=dict(zip(ss,b[:len(ss)]))
ref=np.mean([eff[n] for n in('Food','Travel','Lifestyle and vlogs')]);F={n:float(np.exp(e-ref)) for n,e in eff.items()}
R['implied']=np.exp(R.v-R.s.map(off)-ref);rng=R.groupby('n').implied.agg(['min','max','size'])
def size(v):return np.exp(np.interp(np.log(np.maximum(v,1)),np.log([20e3,87e3,275e3,850e3]),np.log(np.array([37,22,16,14])/22)))
FMT={'mention':(.5,.7,.8),'segment':(1,1,1),'full_video':(1.33,2,3)}
def rnd(x):
    x=np.asarray(x,float);k=10**(np.floor(np.log10(np.maximum(x,1)))-1);return (np.round(x/k)*k).astype(int)
if __name__=='__main__':
    print(pd.DataFrame({'factor':F}).join(rng).sort_values('factor').round(2).to_string())
    c=pd.read_csv(P+'creators_india.csv')[['creator_id','niche','tier','subscribers','meets_minimum']]
    e=pd.read_pickle(os.path.expanduser(f"{paths.work('views_long')}oct/v.pkl"));e=e[e.age_days>=30].sort_values(['creator_id','t']);m=e.groupby('creator_id').tail(10).groupby('creator_id').views.median().rename('usual_views_old_counting')
    c=c.merge(m,on='creator_id');assert len(c)==1188
    v=c.usual_views_old_counting;c['rate_per_view']=(MID*c.niche.map(F)*size(v)).round(3);seg=np.maximum(v*c.rate_per_view,FLOOR);c['at_minimum_fee']=v*c.rate_per_view<FLOOR
    for f,(a,q,z) in FMT.items():
        c[f+'_low']=rnd(np.maximum(seg*LOW/MID,FLOOR)*a);c[f+'_usual']=rnd(seg*q);c[f+'_high']=rnd(np.maximum(seg,FLOOR)*HIGH/MID*(z if f!='full_video' else q*1.0))
    c.to_pickle('c.pkl');print(c.at_minimum_fee.mean());print(c.groupby('tier')[['segment_usual','full_video_usual']].quantile([.25,.5,.75]).unstack().to_string())
    print(c.pivot_table(index='niche',columns='tier',values='segment_usual',aggfunc='median').to_string())
