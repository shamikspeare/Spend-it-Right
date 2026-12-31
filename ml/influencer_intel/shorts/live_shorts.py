"""Shorts forecast for today: average views of a creator's next 5 Shorts, with an 80% range. Same method as the tested Shorts model, minus the plan inputs (topic and length of the next Shorts), which nobody knows yet.
1 grow young Shorts to their expected 30-day count  2 creator inputs on the live date  3 test the no-plan version on 28 Sep and 28 Oct  4 train on everything known and forecast"""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('views_shorts',__file__)
import sys,numpy as np,pandas as pd;from lib import *
SH=f"{paths.work('views_shorts')}";LIVE='2026-12-28'
g=pd.read_csv('growth_curve.csv');gd=dict(zip(g.a.round().astype(int),g['mean']))
d=pd.read_pickle(SH+'oct/v.pkl');a=d.age_days.values;up=np.array([sum(gd[k] for k in range(max(int(x),4),30)) if x<30 else 0 for x in a]);d['views']=(d.views+1)*np.exp(up)-1;d['pub_views']=d.views;d.to_pickle('now/v.pkl')
s=open(paths.near(__file__)+'build2.py').read()
def r(x,y):
    global s;assert s.count(x)==1,(x,s.count(x));s=s.replace(x,y)
r('DS=[TEST-30*k for k in range(19)]','DS=[TEST]');r('or n>=len(ix) ','');r(' or T[n]>D+WIN or AG[ix[n]]<30','');r('yy[k30:]+=rng.normal(0,1,k-k30)*sd;','')
i=s.index('        hh=h[-150:]');j=s.index('        R.append(r)');s=s[:i]+s[j:];s=s[:s.index("E.to_pickle(dr+'/e.pkl')")]+"E.to_pickle(dr+'/e.pkl');print('live creators',E.shape)\n"
old=sys.argv;sys.argv=['x','now',LIVE,'7'];exec(compile(s,'live','exec'),{'__name__':'live','__file__':__file__});sys.argv=old
F=OLD+KF+NEW;y='N5_y'
def pt(tr,te):return (2*np.mean([lg(tr,te,F,y,'b',seed=i)[0] for i in(0,1,2)],0)+others(tr,te,F,y,'b',('mlp',))['mlp'])/3
def qs(tr,te):return [np.mean([lg(tr,te,F,y,'b','quantile',seed=i,alpha=al)[0] for i in(0,1)],0) for al in(.1,.9)]
def widen(E,T,ks=(3,5,7)):
    sc=[]
    for k in ks:
        tr,c=split(E,5,T-30*k);lo,hi=qs(tr,c);sc.append(np.maximum(lo-c[y].values,c[y].values-hi))
    return np.quantile(np.concatenate(sc),.8)
R=[]
for f in('sep','oct'):
    E=load(SH+f);T=E.D.max();tr,te=split(E,5,T);p=pt(tr,te);lo,hi=qs(tr,te);w=widen(E,T);z=te[y].values;L,H=np.minimum(p,lo-w),np.maximum(p,hi+w)
    full=pd.read_csv(f'{SH}{f}/predictions.csv');full=full[(full.target=='views')&(full.next_videos==5)].set_index('creator_id').predicted.reindex(te.creator_id).values
    e=lambda q:round(np.abs(q-z).mean(),3);R.append(dict(date=f,n=len(te),no_plan=e(p),with_plan=e(np.log(full)),recent_avg=e(te.pub_avg10.values),median=e(te.pub_med10.values),miss=round(np.median(np.abs(np.exp(p-z)-1)),3),bias=round((z-p).mean(),3),cover=round(((z>=L)&(z<=H)).mean(),3)))
print(pd.DataFrame(R).to_string(index=False))
E=load(SH+'oct');N=pd.read_pickle('now/e.pkl');A=pd.concat([pd.read_pickle(SH+'oct/e.pkl'),N],ignore_index=True);A.to_pickle('now/e_all.pkl')
import os;os.makedirs('all',exist_ok=True);A.to_pickle('all/e.pkl');E=load('all');T=N.D.iloc[0];tr=E[E[y].notna()&(E.D<T-1)];tr=tr[tr.N5_last<=T-30];te=E[E.D==T]
p=pt(tr,te);lo,hi=qs(tr,te);w=widen(E[E.D<T-1],E[E.D<T-1].D.max(),(0,2,4))
o=pd.DataFrame(dict(creator_id=te.creator_id.values,shorts_views=np.exp(p),low=np.exp(np.minimum(p,lo-w)),high=np.exp(np.maximum(p,hi+w)),recent_median10=np.exp(te.pub_med10.values),shorts_last_90_days=te.up90.values)).sort_values('creator_id');o.to_csv('shorts_forecast.csv',index=False,float_format='%.4g')
print(len(tr),'training rows',len(o),'creators; forecast / recent median',(o.shorts_views/o.recent_median10).describe(percentiles=[.05,.5,.95]).round(2).to_dict(),'range ratio',(o.high/o.low).median().round(1))
