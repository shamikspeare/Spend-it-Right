"""Campaign Auditor, part 1: fake engagement, loyalty, steadiness. One row per creator.
Input: dataset/indian_videos_5y.csv (counts read 27 Dec 2026), collected comments. Output: number_checks.csv"""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
import pandas as pd,numpy as np,lightgbm as lgb,json,gzip,collections,sys
from sklearn.model_selection import GroupKFold
D=f"{paths.work('planner_tests')}";OUT=f"{paths.work('planner_tests')}ao/"
RECENT=40;MIN=8
def load():
    v=pd.read_csv(paths.RAW+'indian_videos_5y.csv',usecols=['video_id','creator_id','niche','tier','upload_date_ist','upload_hour_ist','duration_sec','views','likes','comments','age_days','settled'])
    v=v[v.settled&(v.views>0)&(v.upload_date_ist<='2026-09-28')].sort_values(['creator_id','upload_date_ist','upload_hour_ist'])
    v=v.groupby('creator_id').tail(RECENT)
    s=pd.read_csv(D+'creators_india.csv',usecols=['creator_id','subscribers','meets_minimum']);s=s[s.meets_minimum=='yes']
    return v.merge(s,on='creator_id').reset_index(drop=True)
def expected(v):
    """Normal likes and comments for a video's views, niche, size, length and age; each creator is scored by a model that never saw them."""
    X=pd.DataFrame(dict(lv=np.log(v.views),ld=np.log(v.duration_sec),age=v.age_days,ls=np.log(v.subscribers),niche=v.niche.astype('category')))
    for k in('likes','comments'):
        ok=v[k].notna()&((v[k]>0)|(k=='likes'));y=np.log1p(v[k]);p=pd.Series(np.nan,index=v.index)
        w=1/v.groupby('creator_id').views.transform('size')
        for a,b in GroupKFold(5,shuffle=True,random_state=0).split(X,groups=v.creator_id):
            t=a[ok.values[a]]
            m=lgb.LGBMRegressor(objective='l1',n_estimators=300,learning_rate=.05,num_leaves=31,min_child_samples=100,subsample=.8,subsample_freq=1,colsample_bytree=.9,verbose=-1,n_jobs=4)
            m.fit(X.iloc[t],y.iloc[t],sample_weight=w.iloc[t]);p.iloc[b]=m.predict(X.iloc[b])
        v['r_'+k]=(y-p).where(ok)
    return v
mad=lambda x:1.4826*np.median(np.abs(x-np.median(x)))
def creator(g):
    o=dict(niche=g.niche.iloc[0],tier=g.tier.iloc[0],subscribers=g.subscribers.iloc[0],n=len(g))
    lv=np.log(g.views.values);o['usual_views']=np.exp(np.median(lv));o['views_per_sub']=o['usual_views']/o['subscribers']
    L=g.dropna(subset=['r_likes']);C=g.dropna(subset=['r_comments']);o['n_l'],o['n_c']=len(L),len(C)
    if len(L)>=MIN:
        r=L.r_likes.values;o['like_gap']=np.median(r);o['like_var']=mad(r)
        x,y=np.log(L.views.values),np.log1p(L.likes.values)
        o['view_like_link']=np.corrcoef(x,y)[0,1] if x.std()>.15 and y.std()>0 else np.nan
        # sudden shift in likes for the views: best split with 6+ videos each side
        o['shift'],o['shift_date']=0.,None
        for i in range(6,len(r)-5):
            d=np.median(r[i:])-np.median(r[:i]);s=max(np.median(np.abs(np.r_[r[:i]-np.median(r[:i]),r[i:]-np.median(r[i:])]))*1.4826,.1)
            z=d/s*np.sqrt(i*(len(r)-i)/len(r))
            if z<o['shift'] and d<-.4: o['shift'],o['shift_date']=z,L.upload_date_ist.iloc[i]
        big=x-np.median(x)>np.log(3);o['empty_spikes']=(big&(r-np.median(r)<-.7)).mean()
    if len(C)>=MIN: o['comment_gap']=np.median(C.r_comments);o['comment_var']=mad(C.r_comments)
    if len(lv)>=MIN:
        t=pd.Series(lv).rolling(9,center=True,min_periods=4).median().values
        o['swing']=np.mean(np.abs(lv-t));o['weak_share']=np.mean(lv-t<np.log(.5));o['top_share']=np.sort(np.exp(lv))[-max(1,len(lv)//10):].sum()/np.exp(lv).sum()
    return pd.Series(o)
def shrink(x,var,n):
    """Empirical Bayes: a creator with few videos is pulled to the average."""
    se=1.57*(var**2)/n;b=max(np.nanvar(x)-np.nanmean(se),1e-6);return np.nanmedian(x)+(x-np.nanmedian(x))*b/(b+se)
def peer(d,x):
    """Robust z against the same niche and size (niche middle + size middle, so small groups stay stable)."""
    r=x-x.groupby(d.niche).transform('median');r=r-r.groupby(d.tier).transform('median');return r/(1.4826*np.nanmedian(np.abs(r-np.nanmedian(r))))
def pct(z): return (z.rank(pct=True)*100).round()
def returning():
    """Share of commenters seen on 2+ of a creator's normal videos, corrected for how many comments we read. Uses anonymous codes."""
    a=collections.defaultdict(list)
    for l in gzip.open(paths.work('comments')+'comments_2026-12-28.jsonl.gz','rt'):
        d=json.loads(l)
        if not d['p'] and len(d['k'])>=10: a[d['c']].append({k[0] for k in d['k']})
    o={}
    for c,s in a.items():
        if len(s)>=3:
            n=collections.Counter(x for y in s for x in y);o[c]=(sum(i>1 for i in n.values())/len(n),len(n),len(s))
    return pd.DataFrame.from_dict(o,orient='index',columns=['returning_share','commenters','vids'])
if __name__=='__main__':
    v=expected(load());v.to_pickle(f"{paths.work('planner_tests')}cache/v.pkl")
    d=pd.DataFrame({c:creator(g) for c,g in v.groupby('creator_id')}).T;d.index.name='creator_id'
    for k in d.columns.difference(['niche','tier','shift_date']): d[k]=pd.to_numeric(d[k])
    d['returning_share']=np.nan;d['commenters']=np.nan;d.to_pickle(f"{paths.work('planner_tests')}cache/d.pkl")
    print(len(d));print(d.describe().T[['count','25%','50%','75%','min','max']].round(3).to_string())
