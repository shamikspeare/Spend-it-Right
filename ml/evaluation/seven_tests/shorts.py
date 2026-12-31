"""Shorts forecast as of a past date, nothing known about the next Shorts. usage: shorts.py sep|oct"""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.use('influencer_intel/shorts')
paths.enter('planner_tests',__file__)
import sys,numpy as np,pandas as pd,os;sys.path.insert(0,f"{paths.work('planner_tests')}sh");os.chdir(paths.work('views_shorts'))
f=sys.argv[1];D={'sep':'2026-09-28','oct':'2026-10-28'}[f]
s=open(paths.use('influencer_intel/shorts')+'build2.py').read()
def go(s,dr):
    a=sys.argv;sys.argv=['x',dr,D,'7'];exec(compile(s,'b','exec'),{'__name__':'b','__file__':__file__});sys.argv=a
if not os.path.exists(f+'/e.pkl'):go(s,f)
def r(x,y):
    global s;assert s.count(x)==1,(x,s.count(x));s=s.replace(x,y)
r('DS=[TEST-30*k for k in range(19)]','DS=[TEST]');r('or n>=len(ix) ','');r(' or T[n]>D+WIN or AG[ix[n]]<30','')
i=s.index('        hh=h[-150:]');j=s.index('        R.append(r)');s=s[:i]+s[j:];s=s[:s.index("E.to_pickle(dr+'/e.pkl')")]+"E.to_pickle(dr+'/e.pkl')\n";go(s,f+'l')
from lib import *
A=pd.read_pickle(f+'/e.pkl');N=pd.read_pickle(f+'l/e.pkl');T=N.D.iloc[0];pd.concat([A[A.D<T-1],N],ignore_index=True).to_pickle(f+'l/e.pkl');E=load(f+'l');F=OLD+KF+NEW;y='N5_y'
tr=E[E[y].notna()&(E.D<T-1)];tr=tr[tr.N5_last<=T-30];te=E[E.D==T];p=(2*np.mean([lg(tr,te,F,y,'b',seed=i)[0] for i in(0,1,2)],0)+others(tr,te,F,y,'b',('mlp',))['mlp'])/3
o=pd.DataFrame(dict(creator_id=te.creator_id.values,views=np.exp(p),med10=np.exp(te.pub_med10.values),up90=te.up90.values));o.to_csv(f"{paths.work('planner_tests')}shorts_{f}.csv",index=False)
q=pd.read_csv(f'{paths.EVAL}shorts_predictions_28{f}.csv').query("target=='views' and next_videos==5").merge(o,on='creator_id');e=lambda a:np.abs(np.log(a/q.actual)).mean().round(3);print(f,len(tr),len(o),'error no plan',e(q.views),'published',e(q.predicted),'median',e(q.recent_median10))
