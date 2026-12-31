"""Engagement rate and score. Rate = likes + comments for each 100 views, expected on the creator's next videos, today's counting.
1 remove the market-wide level of each half-month (YouTube's August 2026 view counting halved everyone's rate)  2 summarise each creator's own history
3 LightGBM + ridge learn how far to trust that history, from many past dates  4 score = expected rate against similar creators."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('campaign_auditor',__file__)
import pandas as pd,numpy as np,lightgbm as lgb,sys
from sklearn.linear_model import RidgeCV
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
D=f'{paths.CREATOR_LISTS}';BASE=['s60','med40','med10']
def load():
    v=pd.read_csv(paths.RAW+'indian_videos_5y.csv',usecols=['video_id','creator_id','niche','upload_date_ist','upload_hour_ist','duration_sec','paid_promotion','views','likes','comments','settled'])
    v=v[v.settled&(v.views>=100)&(v.duration_sec>0)&v.likes.notna()].sort_values(['creator_id','upload_date_ist','upload_hour_ist']).reset_index(drop=True)
    v['t']=pd.to_datetime(v.upload_date_ist);v['paid']=v.paid_promotion.astype(str).eq('True').astype(float);v['lv']=np.log(v.views);v['ld']=np.log(v.duration_sec)
    v['e']=np.log((v.likes+v.comments.fillna(0)+.5)/v.views);v['l']=np.log((v.likes+.5)/v.views);v['c']=np.log((v.comments+.5)/v.views);v['p']=(v.t.dt.year*24+v.t.dt.month*2+(v.t.dt.day>15)).astype(int)
    s=pd.read_csv(D+'creators_india.csv').set_index('creator_id');v['ls']=np.log(v.creator_id.map(s.subscribers));return v
def level(x,col):
    """Market level for each half-month, after taking out each creator's own level; niches may differ a little."""
    x=x[x.t>x.t.max()-pd.Timedelta(days=900)][['creator_id','niche','p',col]].dropna();a=0
    for _ in range(12):
        m=(x[col]-a).groupby(x.p).median();r=x[col]-x.p.map(m);a=r.groupby(x.creator_id).transform('median')
    r=x[col]-x.p.map(m)-a;g=r.groupby([x.niche,x.p]);n=g.size();k=(g.median()*n/(n+100));return m,k
def adjust(x,col,L):
    m,k=L;i=pd.MultiIndex.from_arrays([x.niche,x.p]);return x[col]-x.p.map(m).fillna(m.iloc[0]).values-k.reindex(i).fillna(0).values
def feats(v,T):
    T=pd.Timestamp(T);x=v[v.t<=T-pd.Timedelta(days=7)];x=x.copy()
    lev={c:level(x,c) for c in('e','l','c')}
    for c in lev: x['a'+c]=adjust(x,c,lev[c])
    x['k']=x.groupby('creator_id').cumcount(ascending=False);x=x[x.k<120];G=lambda n:x[x.k<n].groupby('creator_id');g=G(40);q=g.ae
    F=pd.DataFrame(dict(n=g.size(),med40=q.median(),med10=G(10).ae.median(),med5=G(5).ae.median(),med120=G(120).ae.median(),lo=q.quantile(.2),hi=q.quantile(.8),like40=g.al.median(),com40=g.ac.median(),like10=G(10).al.median(),com10=G(10).ac.median(),lv=g.lv.median(),lv10=G(10).lv.median(),lvsd=g.lv.std(),ld=g.ld.median(),ld10=G(10).ld.median(),ls=g.ls.first(),paid=g.paid.mean()))
    F['sd']=F.hi-F.lo;F['trend']=F.med10-F.med40;F['drift']=F.med40-F.med120;w=.5**(x.k/12);F['s60']=(x.ae*w).groupby(x.creator_id).sum()/w.groupby(x.creator_id).sum()
    F['gap_days']=(T-g.t.max()).dt.days;F['pace']=(g.t.max()-g.t.min()).dt.days/F.n
    y=x[x.k<40];b=y.lv-y.groupby('creator_id').lv.transform('mean');F['slope']=((b*y.ae).groupby(y.creator_id).sum()/((b*b).groupby(y.creator_id).sum()+3))  # bigger videos usually get a lower rate
    F['views_rel']=F.lv-F.ls;F['niche']=g.niche.first();F['nm']=F.med40.groupby(F.niche).transform('median')
    m,k=lev['e'];last=m.index[-3:-1] if len(m)>3 else m.index;F['now']=m[last].mean()+F.niche.map(lambda i:np.mean([k.get((i,p),0) for p in last]));return F[F.n>=5]
def target(v,T,F,days=45,k=5):
    T=pd.Timestamp(T);y=v[(v.t>T)&(v.t<=T+pd.Timedelta(days=days))].groupby('creator_id').head(k);g=y.groupby('creator_id').e;return (g.mean().where(g.size()>=3)-F.now).reindex(F.index)
# Dates whose results fall inside YouTube's August 2026 counting change teach the wrong lesson, so they are never used for training.
def clean(T): return not '2026-06-28'<T<'2026-10-01'
NUM=['n','med40','med10','med5','med120','lo','hi','like40','com40','like10','com10','lv','lv10','lvsd','ld','ld10','ls','paid','sd','trend','drift','s60','gap_days','pace','slope','views_rel','nm']
def fit(A):
    """Both models predict only the correction to the recent weighted average, so with no signal they fall back on it."""
    A=A[A.y.notna()];X=A[NUM];y=A.y-A.s60;med=X.median();lin=make_pipeline(StandardScaler(),RidgeCV(np.logspace(0,4,9))).fit(X.fillna(med).clip(X.quantile(.005),X.quantile(.995),axis=1),y.clip(-1.5,1.5));B=(X.quantile(.005),X.quantile(.995))
    ms=[lgb.train(dict(objective='huber',alpha=.5,learning_rate=.03,num_leaves=12,min_child_samples=150,feature_fraction=.5,bagging_fraction=.7,bagging_freq=1,lambda_l2=20,verbose=-1,num_threads=4,seed=s),lgb.Dataset(X,y),250) for s in range(3)]
    return ms,lin,med,B
def predict(M,F):
    ms,lin,med,B=M;X=F[NUM];return F.s60+.5*np.mean([m.predict(X) for m in ms],0)+.5*lin.predict(X.fillna(med).clip(*B,axis=1))
def score(F,p):
    """Expected rate against what is normal for the niche at similar views and length; rank 0-100 inside the niche."""
    X=pd.concat([pd.get_dummies(F.niche).astype(float),pd.DataFrame(dict(a=F.lv-12,b=(F.lv-12)**2,c=F.ld-6.5,d=(F.lv-12).clip(lower=0)))],axis=1);w=np.ones(len(F))
    for _ in range(30):  # robust fit: a few extreme creators do not move what is normal
        W=X.mul(np.sqrt(w),axis=0);b=np.linalg.lstsq(W.values,(p*np.sqrt(w)).values,rcond=None)[0];r=p-X.values@b;w=1/np.maximum(r.abs(),.05)
    return p-r,(r.groupby(F.niche).rank(pct=True)*100).clip(1,100)
def instagram_score(ratio):
    """Tie-break only. Up to 1: more Instagram followers for each subscriber is better (50 to 100). Above 1: an Instagram influencer (below 40). Unknown: 50."""
    r=ratio.astype(float).clip(lower=.001);return pd.Series(np.where(r.isna(),50,np.where(r<=1,50+50*np.clip(1+np.log10(r)/2,0,1),40*np.clip(1-np.log10(r),0,1))),ratio.index).round()
