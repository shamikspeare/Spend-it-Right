"""Campaign Auditor: an outside count of real people. SponsorBlock (CC BY-NC-SA 4.0) counts how often its users, who are real people with a browser add-on, passed a marked part of a video.
Bought views and likes do not raise that count. So views that grow without it are odd, even when likes were bought too.
Input: rows of the public SponsorBlock table for our videos (submitter ids dropped). About a third of our creators have enough marked videos."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
import pandas as pd,numpy as np,lightgbm as lgb
MINP,NEED=5,5
def panel(rows,v):
    s=pd.read_csv(rows);s=s[(s.shadowHidden==0)&(s.hidden==0)&(s.votes>=0)&(s.actionType=='skip')]
    g=s.groupby('videoID').agg(pv=('views','max'),pn=('views','size'),t=('timeSubmitted','min'),pstart=('startTime','min'));g=g[g.pv>=MINP]
    v=v.join(g,on='video_id');v['pdelay']=((pd.to_datetime(v.t,unit='ms')-pd.to_datetime(v.upload_date_ist)).dt.total_seconds()/86400).clip(0,1500);v['pwhen']=v.t/864e5;return v.drop(columns='t')
def X(v,k,N,L):
    """k 'views' or 'likes': the number we test the real viewers against."""
    x=pd.DataFrame(dict(a=np.log(v.views) if k=='views' else np.log1p(v.likes),pn=v.pn,pdelay=v.pdelay,pstart=v.pstart,share=v.pstart/v.duration_sec,ld=np.log(v.duration_sec),age=v.age_days,pwhen=v.pwhen,ls0=np.log(v.subs0)))
    x['niche']=pd.Categorical(v.niche,categories=N);x['lang']=pd.Categorical(v.lang,categories=L);return x
def fit(v,fold,N,L):
    M={};fo=fold.loc[v.creator_id].values;w=1/np.sqrt(v.groupby('creator_id').pv.transform('count').clip(lower=1))
    for k in('views','likes'):
        ok=(v.pv.notna()&v[k].notna()).values;x=X(v,k,N,L)
        for f in range(5):
            t=ok&(fo!=f);M[k,f]=lgb.train(dict(objective='l1',learning_rate=.05,num_leaves=15,min_child_samples=60,feature_fraction=.8,bagging_fraction=.7,bagging_freq=1,lambda_l2=5,verbose=-1,num_threads=4,seed=0),lgb.Dataset(x[t],np.log(v.pv[t]),weight=w[t]),250)
    return M
def gaps(v,M,fold,N,L):
    fo=fold.loc[v.creator_id].values;v=v.copy()
    for k in('views','likes'):
        ok=(v.pv.notna()&v[k].notna()).values;p=np.full(len(v),np.nan);x=X(v,k,N,L)
        for f in range(5):
            m=ok&(fo==f)
            if m.any(): p[m]=M[k,f].predict(x[m],num_threads=4)
        v['p_'+k]=np.log(v.pv)-p
    return v
def feats(v):
    """Per creator g: real viewers against views (pv_) and against likes (pl_); negative = fewer real people than normal."""
    G=v.groupby('g');n=v[v.new&v.pv.notna()];o=v[~v.new&v.pv.notna()];c=n.groupby('g').size().reindex(G.size().index).fillna(0);F=pd.DataFrame(dict(p_n=c));ok=c>=NEED
    for k,s in(('p_views','pv'),('p_likes','pl')):
        g=n.groupby('g')[k];h=o.groupby('g')[k];F[s+'_gap']=g.median().reindex(F.index).where(ok);F[s+'_lo']=g.quantile(.15).reindex(F.index).where(ok);F[s+'_iqr']=(g.quantile(.75)-g.quantile(.25)).reindex(F.index).where(ok)
        F[s+'_vs_old']=F[s+'_gap']-h.median().where(h.size()>=NEED).reindex(F.index)
        r=n[n.k<15].groupby('g')[k];F[s+'_late']=r.median().where(r.size()>=3).reindex(F.index)-F[s+'_gap']
    d=n[['g','p_views','views','r_comments','r_likes']].assign(lv=np.log(n.views));m=d.groupby('g');
    for a,b,s in(('lv','p_views','pv_slope'),('r_comments','p_views','pv_comments')):
        e=d[['g',a,b]].dropna();q=e.groupby('g')[[a,b]].transform('mean');x,y=e[a]-q[a],e[b]-q[b];F[s]=((x*y).groupby(e.g).sum()/((x*x).groupby(e.g).sum()+1)).where(e.groupby('g').size()>=NEED).reindex(F.index)
    return F
