"""Frozen Influencer Intel video model, asked: how many views would this creator's next long video get on topic T?
A topic is stood in for by real videos on that topic (title and tag vectors) from other creators."""
import numpy as np,pandas as pd,lightgbm as lgb
from app import config
from .features import load,OLD,KF,NEW
SF=OLD+KF+NEW;AX,SX=np.array([0,7,10,14,21,30.]),np.array([.6,.371,.287,.201,.093,0])
class TM:
    def __init__(s,dr,D=None,settle=7,blur=True,vectors=None):
        """dr: folder with v.pkl (videos) and e.pkl (creator inputs). vectors: title vectors of the same videos."""
        dr=str(dr)
        s.d=d=pd.read_pickle(dr+'/v.pkl');s.X=np.load(vectors or config.VIDEO_VECTORS,mmap_mode='r');s.E=E=load(dr).reset_index(drop=True);s.D=D=E.D.max() if D is None else D
        s.rows=E[E.D==D].set_index('creator_id');s.t=d.t.values;s.Y=np.log(d.views.values+1.);s.DU=np.log(d.duration_sec.values);s.TP=d.topic.values;s.LU=d.logU.values;s.ST=settle;s.blur=blur
        base=pd.Series(s.Y).groupby(d.creator_id.values).transform(lambda x:x.shift(1).rolling(30,min_periods=8).median()).values;lift=np.clip(s.Y-base,-2.5,2.5);ok=np.isfinite(lift);K=s.TP.max()+1;t=s.t
        def shr(m):
            n=np.bincount(s.TP[m],minlength=K);q=np.bincount(s.TP[m],weights=lift[m],minlength=K);g=lift[m].mean();return (q+30*g)/(n+30)-g
        s.MR=shr(ok&(t<D-settle)&(t>=D-90-settle));s.ML=shr(ok&(t<D-settle)&(t>=D-760))
        s.gi={c:(g[0],g[-1]+1) for c,g in d.groupby('creator_id',sort=False).indices.items()};s.m=[lgb.Booster(model_file=str(config.VIEWS_MODEL/f'video_{i}.txt')) for i in(0,1)]
        s.F=s.m[0].feature_name()
    def feats(s,c,V,du,tp,j=0):
        """V: vectors of the hypothetical videos, du: log length in seconds (None = creator's usual), tp: their topic clusters"""
        a,b=s.gi[c];T=s.t[a:b];n=np.searchsorted(T,s.D);k=np.searchsorted(T,s.D-s.ST);h=np.arange(a+max(0,k-200),a+k);yh=s.Y[h]
        if s.blur:yh=yh+np.random.default_rng(1).normal(0,1,len(h))*np.interp(s.D-s.t[h],AX,SX)
        z=np.clip(yh-pd.Series(yh).rolling(31,center=True,min_periods=5).median().values,-2.5,2.5);rec=.5**((s.D-s.t[h])/365);u=np.arange(a+max(0,n-30),a+n);md=np.median(s.DU[u])
        du=np.full(len(V),md) if du is None else du;XH=np.asarray(s.X[h[0]:h[-1]+1]);S=V@XH.T;w1=np.exp((S-1)/.15)*rec;w2=np.exp((S-1)/.05)*rec;wd=np.exp(-((s.DU[h][None]-du[:,None])/.3)**2)*rec
        r5=yh-np.median(yh[-30:]);j3=np.argsort(-S,1)[:,:5];sim=np.take_along_axis(S,j3,1)
        o=pd.DataFrame(dict(j=float(j),v_dur=du-md,v_len=du,v_durlift=(wd*z).sum(1)/(wd.sum(1)+2),v_top=(w1*z).sum(1)/(w1.sum(1)+.4),v_series=(w2*z).sum(1)/(w2.sum(1)+.15),v_seriesn=w2.sum(1),v_topmax=S.max(1),v_topfit=V@XH.mean(0),v_near5=(np.clip(r5[j3],-2.5,2.5)*sim).sum(1)/(sim.sum(1)+.5),v_now=s.MR[tp],v_long=s.ML[tp]))
        for q in range(16):o[f'z{q}']=V[:,q]
        o['creator_id']=c;return o
    def predict(s,fs):
        """log views on the old counting scale"""
        A=pd.concat(fs,ignore_index=True);S=s.rows.loc[A.creator_id,SF].reset_index(drop=True);b=S.b.values;M=pd.concat([A,S],axis=1)[s.F]
        return np.mean([m.predict(M,num_threads=4) for m in s.m],0)+b
