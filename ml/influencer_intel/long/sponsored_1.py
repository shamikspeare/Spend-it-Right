"""Sponsored video vs the same creator's normal videos around it (up to 5 before and 5 after, within 90 days). Settled long videos, old counting scale. CIs resample creators."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('views_long',__file__)
import pandas as pd,numpy as np
d=pd.read_pickle('oct/v.pkl').reset_index(drop=True);d=d[d.age_days>=30].reset_index(drop=True)
d['Y']=np.log(d.views+1.);d['DU']=np.log(d.duration_sec);d['ER']=np.where((d.likes>0)&(d.views>=100),np.log((d.likes+d.comments.fillna(0))/d.views.clip(lower=1)),np.nan);d['LK']=np.where(d.likes>0,np.log(d.likes),np.nan)
R=[]
for c,g in d.groupby('creator_id',sort=False):
    p=g.paid_promotion.values.astype(bool)
    if not p.any():continue
    t=g.t.values;q=np.where(~p)[0];Y,ER,DU,TP=g.Y.values,g.ER.values,g.DU.values,g.topic.values
    for i in np.where(p)[0]:
        k=np.searchsorted(q,i);a=q[max(0,k-5):k];b=q[k:k+5];a=a[t[i]-t[a]<=90];b=b[t[b]-t[i]<=90]
        if len(a)<2 or len(b)<2:continue
        j=np.r_[a,b];bef=q[max(0,k-10):k]
        R.append((c,g.niche.values[0],t[i],Y[i]-Y[j].mean(),Y[i]-np.median(Y[j]),Y[i]-np.log(np.exp(Y[j]).mean()),ER[i]-np.nanmean(ER[j]) if np.isfinite(ER[j]).any() else np.nan,DU[i]-DU[j].mean(),(TP[j]==TP[i]).mean(),p.mean()))
R=pd.DataFrame(R,columns='c niche t dmean dmed davg der ddu same share'.split());R.to_pickle('paid_pairs.pkl')
print('sponsored',d.paid_promotion.sum(),'matched',len(R),'creators',R.c.nunique(),'of',d.creator_id.nunique())
def cb(x,col):
    g=x.dropna(subset=[col]).groupby('c')[col].agg(['sum','size']);r=np.random.default_rng(0);i=r.integers(0,len(g),(2000,len(g)));s,n=g['sum'].values,g['size'].values;b=s[i].sum(1)/n[i].sum(1);return [round(float(np.exp(v)-1)*100,1) for v in(s.sum()/n.sum(),*np.quantile(b,[.025,.975]))]
for col in('dmean','dmed','davg','der'):print(col,'% diff',cb(R,col),'| creator-equal',round((np.exp(R.groupby('c')[col].mean().mean())-1)*100,1))
X=np.c_[np.ones(len(R)),R.ddu.clip(-1.5,1.5)];w=np.linalg.lstsq(X,R.dmean,rcond=None)[0];print('length diff',round(np.exp(R.ddu.mean()),2),'length-adjusted %',round((np.exp(w[0])-1)*100,1),'slope',w[1].round(3))
print('share below own normal',(R.dmed<0).mean().round(3))
yr=pd.to_datetime('2021-12-27')+pd.to_timedelta(R.t,'D') if np.issubdtype(R.t.dtype,np.number) else R.t
for y,g in R.groupby(pd.DatetimeIndex(yr).year):print(y,len(g),cb(g,'dmean'))
print(pd.DataFrame({n:[len(g),g.c.nunique()]+cb(g,'dmean')+cb(g,'der') for n,g in R.groupby('niche')},index='n creators views lo hi eng lo hi'.split()).T.to_string())
g=R.groupby('c').dmean.agg(['mean','size','var']);g=g[g['size']>=5];print('creators 5+',len(g),'sd of creator means',g['mean'].std().round(3),'expected from noise',np.sqrt((g['var']/g['size']).mean()).round(3))
