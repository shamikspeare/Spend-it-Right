"""Campaign Auditor, detector: a LightGBM model that learns normal creators against planted fakes.
No public list of Indian creators with bought views exists, so fakes are planted into real creators (never the same creator in training and scoring).
New information against the first version: the creator's own older videos, their Shorts, and lifetime views for each subscriber."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('campaign_auditor',__file__)
import pandas as pd,numpy as np,lightgbm as lgb,pickle,sys,os
from sklearn.model_selection import GroupKFold
import real_viewers as rv
D=os.environ.get('AUD_D',f'{paths.CREATOR_LISTS}');OUT=os.environ.get('AUD_OUT',f'{paths.AUDITOR}');C=os.environ.get('AUD_C',paths.work('campaign_auditor'))
NEW,OLD=40,80
def load():
    v=pd.read_csv(paths.RAW+'indian_videos_5y.csv',usecols=['video_id','creator_id','niche','tier','upload_date_ist','upload_hour_ist','duration_sec','views','likes','comments','age_days','settled','audio_language'])
    v=v[v.settled&(v.views>0)].sort_values(['creator_id','upload_date_ist','upload_hour_ist'])
    k=v.groupby('creator_id').cumcount(ascending=False);v['new']=k<NEW;v['k']=k
    old=v[~v.new].groupby('creator_id',group_keys=False).apply(lambda g:g.iloc[np.linspace(0,len(g)-1,min(OLD,len(g))).astype(int)],include_groups=True) if False else v[(~v.new)&((k-NEW)%np.maximum(1,((v.groupby('creator_id').creator_id.transform('size')-NEW)//OLD).clip(lower=1))==0)]
    v=pd.concat([v[v.new],old]).sort_values(['creator_id','k'],ascending=[True,False])
    c=pd.read_csv(D+'creators_india.csv');c=c[c.meets_minimum=='yes'][['creator_id','subscribers','total_videos','total_channel_views']]
    v=v.merge(c,on='creator_id').reset_index(drop=True);v['lang']=v.audio_language.str.lower().str.split('-').str[0];v['lang']=v.lang.fillna(v.groupby('creator_id').lang.transform(lambda x:x.mode().iloc[0] if x.notna().any() else None));v['subs0']=v.subscribers
    return rv.panel(C+'sponsorblock_rows.csv',v)
def shorts():
    s=pd.read_csv(paths.RAW+'indian_shorts.csv',usecols=['creator_id','views','likes','comments','duration_sec']);s=s[s.views>=100]
    s['a']=np.log((s.likes+1)/s.views);s['b']=np.log((s.comments+1)/s.views);g=s.groupby('creator_id')
    return pd.DataFrame(dict(s_like=g.a.median(),s_comment=g.b.median(),s_views=np.log(g.views.median()),s_n=g.size())).where(lambda x:x.s_n>=8)
def X_video(v):
    f=['lv','ld','age','ls','niche'];x=pd.DataFrame(dict(lv=np.log(v.views),ld=np.log(v.duration_sec.clip(lower=1)),age=v.age_days,ls=np.log(v.subscribers)));x['niche']=pd.Categorical(v.niche,categories=NICHES);return x[f]
NICHES=['Beauty and fashion','Education and science','Entertainment and comedy','Finance and business','Food','Gaming','Health and fitness','Lifestyle and vlogs','Tech','Travel']
def fit_expected(v,fold):
    """Normal likes and comments, five models; each creator is scored by the one that never saw them."""
    x=X_video(v);w=1/v.groupby('creator_id').views.transform('size');M={}
    for k in('likes','comments'):
        ok=(v[k].notna()&((v[k]>0)|(k=='likes'))).values;y=np.log1p(v[k])
        for f in range(5):
            t=ok&(fold.loc[v.creator_id].values!=f)
            M[k,f]=lgb.train(dict(objective='l1',learning_rate=.06,num_leaves=31,min_child_samples=100,bagging_fraction=.7,bagging_freq=1,feature_fraction=.9,verbose=-1,num_threads=4,seed=0),lgb.Dataset(x[t],y[t],weight=w[t]),220)
    M['p']=rv.fit(v,fold,NICHES,LANGS);return M
LANGS=['hi','en','ta','te','ml','kn','bn','mr','pa','gu','ur']
def gaps(v,M,fold):
    x=X_video(v);fo=fold.loc[v.creator_id].values;v=v.copy()
    for k in('likes','comments'):
        p=np.empty(len(v))
        for f in range(5):
            m=fo==f
            if m.any(): p[m]=M[k,f].predict(x[m],num_threads=4)
        v['r_'+k]=(np.log1p(v[k])-p).where(v[k].notna()&((v[k]>0)|(k=='likes')))
    return rv.gaps(v,M['p'],fold,NICHES,LANGS)
def breaks(v,c):
    """Largest lasting change over the creator's whole history (6+ videos on each side): how big, and how clear."""
    d=v[['g','k',c]].dropna().sort_values(['g','k'],ascending=[True,False]);d[c]=d[c].clip(-4,4);g=d.groupby('g')[c];i=g.cumcount()+1;n=g.transform('size');s=g.cumsum();S=g.transform('sum');ss=(d[c]**2).groupby(d.g).transform('sum')
    a,b=s/i,(S-s)/(n-i).clip(lower=1);e=(ss-i*a**2-(n-i)*b**2).clip(lower=0);z=(b-a)*np.sqrt(i*(n-i)/n)/np.sqrt(e/(n-2).clip(lower=1)+.02);ok=(i>=6)&(n-i>=6);z=z.where(ok).dropna();j=z.abs().groupby(d.g.loc[z.index]).idxmax()
    return pd.Series((b-a).loc[j].values,d.g.loc[j].values),pd.Series(z.loc[j].values,d.g.loc[j].values)
def feats(v):
    """One row per group g (a creator, real or planted). Vectorised medians and slopes."""
    v=v.assign(lv=np.log(v.views),ll=np.log1p(v.likes),lc=np.log1p(v.comments).where(v.comments>0));n=v[v.new];o=v[~v.new];G=n.groupby('g');H=o.groupby('g');q=lambda a,c,p:a[c].quantile(p)
    F=pd.DataFrame(dict(n=G.size(),n_old=H.size()));A=v.groupby('g').first()
    for c,s in(('r_likes','like'),('r_comments','comment')):
        ok=G[c].count()>=8;F[s+'_gap']=q(G,c,.5).where(ok);F[s+'_lo']=q(G,c,.1).where(ok);F[s+'_hi']=q(G,c,.9).where(ok);F[s+'_iqr']=(q(G,c,.75)-q(G,c,.25)).where(ok);F[s+'_skew']=F[s+'_hi']+F[s+'_lo']-2*F[s+'_gap']
        F[s+'_vs_old']=F[s+'_gap']-q(H,c,.5).where(H[c].count()>=10)
        last=n[n.k<15].groupby('g')[c].median();prev=n[n.k>=15].groupby('g')[c].median();F[s+'_late']=(last-prev).where(ok)
        F[s+'_last_vs_old']=last-q(H,c,.5).where(H[c].count()>=10)
    F['views_vs_old']=q(G,'lv',.5)-q(H,'lv',.5).where(H.size()>=10);F['views_late']=n[n.k<15].groupby('g').lv.median()-n[n.k>=15].groupby('g').lv.median()
    F['views_iqr']=q(G,'lv',.75)-q(G,'lv',.25);F['views_old_iqr']=q(H,'lv',.75)-q(H,'lv',.25)
    def slope(a,b):
        d=n[['g',a,b]].dropna();m=d.groupby('g')[[a,b]].transform('mean');x,y=d[a]-m[a],d[b]-m[b];k=d.g;sxy=(x*y).groupby(k).sum();sx=(x*x).groupby(k).sum();sy=(y*y).groupby(k).sum();N=d.groupby('g').size()
        return (sxy/sx).where((N>=8)&(sx/N>.02)),(sxy/np.sqrt(sx*sy)).where((N>=8)&(sx/N>.02)&(sy>0))
    F['like_slope'],F['like_link']=slope('lv','ll');F['comment_slope'],F['comment_link']=slope('lv','lc');F['gap_slope'],F['gap_link']=slope('lv','r_likes');_,F['gaps_together']=slope('r_likes','r_comments')
    F['like_minus_comment']=F.like_gap-F.comment_gap
    F['like_rate']=n.assign(z=np.log((n.likes+1)/n.views)).groupby('g').z.median();F['like_rate_hi']=n.assign(z=np.log((n.likes+1)/n.views)).groupby('g').z.quantile(.9);F['comment_rate']=n.assign(z=np.log((n.comments+1)/n.views)).groupby('g').z.median()
    F['like_vs_shorts']=F.like_rate-A.s_like;F['comment_vs_shorts']=F.comment_rate-A.s_comment;F['views_vs_shorts']=q(G,'lv',.5)-A.s_views
    F['lv']=q(G,'lv',.5);F['ls']=np.log(A.subscribers);F['views_per_sub']=F.lv-F.ls;F['subs_per_view']=F.ls-np.log(A.total_channel_views.clip(lower=1));F['videos_total']=np.log(A.total_videos.clip(lower=1));F['shorts_share_views']=A.s_views-F.lv
    F['like_per_sub']=n.groupby('g').ll.median()-F.ls;F['comment_per_sub']=n.groupby('g').lc.median()-F.ls
    for c,s in(('r_likes','like'),('r_comments','comment')): F[s+'_break'],F[s+'_break_z']=breaks(v,c)
    F=F.join(rv.feats(v));F['returning']=A.returning;F['mood']=A.mood;F['niche']=pd.Categorical(A.niche,categories=NICHES);F['creator_id']=A.creator_id;return F
# ---- planted fakes. The start date of a fake is random, so it never lines up with our 40-video window. Bought views also raise the channel's lifetime views, as they would in real life.
def mul(v,m,k): 
    add=((k-1)*v.views[m]).groupby(v.g[m]).sum();v.loc[m,'views']=(v.views[m]*k).round();v['total_channel_views']+=v.g.map(add).fillna(0)
def plant(v,kind,r):
    v=v.copy();g=v.g.unique();U=lambda a,b:v.g.map(pd.Series(np.exp(r.uniform(np.log(a),np.log(b),len(g))),g));z=pd.Series(r.random(len(v)),v.index);jit=pd.Series(np.exp(r.normal(0,.2,len(v))),v.index)
    if kind=='views on some videos': m=v.new&(z<U(.2,.6));mul(v,m,(U(2,8)*jit)[m].clip(lower=1.2))
    elif kind=='views on all recent videos': m=v.k<U(20,120);mul(v,m,(U(2,6)*jit)[m].clip(lower=1.2))
    elif kind=='views on the latest videos': m=v.new&(v.k<U(6,25));mul(v,m,(U(2,6)*jit)[m].clip(lower=1.2))
    elif kind=='views on every video ever': m=v.views>0;mul(v,m,(U(2,6)*jit)[m].clip(lower=1.2))
    elif kind=='likes on recent videos': m=v.k<U(20,120);v.loc[m,'likes']=np.minimum(v.likes*U(2.5,6)*jit,np.maximum(v.likes,v.views*.4))[m].round()
    elif kind=='likes on some videos': m=v.new&(z<U(.2,.6));v.loc[m,'likes']=np.minimum(v.likes*U(3,8)*jit,np.maximum(v.likes,v.views*.4))[m].round()
    elif kind=='subscribers': v['subscribers']=(v.subscribers*U(3,10)).round()
    elif kind.startswith('package of views and likes'):  # views and likes (sometimes comments) bought together, in random shares; new, used in training
        w=pd.Series(r.integers(0,3,len(g)),g);w=v.g.map(w);m=((w==0)&(v.k<U(20,120)))|((w==1)&v.new&(v.k<U(6,25)))|((w==2)&v.new&(z<U(.2,.6)));k=(U(2,8)*jit).clip(lower=1.2);a=v.g.map(pd.Series(r.uniform(.2,1.1,len(g)),g));b=v.g.map(pd.Series(np.where(r.random(len(g))<.6,0,r.uniform(0,.8,len(g))),g))
        n0,c0=v.likes.copy(),v.comments.copy();mul(v,m,k[m]);v.loc[m,'likes']=(n0*(1+a*(k-1)))[m].round();v.loc[m,'comments']=(c0*(1+b*(k-1)))[m].round()
    # kinds kept out of training, for the final test only
    elif kind=='views with some likes added': k=U(3,6);n0=v.likes.copy();m=v.k<U(20,120);mul(v,m,(k*jit)[m]);v.loc[m,'likes']=(n0*(1+.5*(k-1)))[m].round()
    elif kind=='views growing slowly': m=v.new&(v.k<30);k=1+(U(3,7)-1)*(30-v.k)/30;mul(v,m,(k*jit)[m].clip(lower=1))
    elif kind=='views on every fifth video': m=v.new&(v.k%5==0);mul(v,m,(U(4,8)*jit)[m])
    elif kind=='views and subscribers': m=v.k<U(20,120);mul(v,m,(U(3,5)*jit)[m]);v['subscribers']=(v.subscribers*U(3,5)).round()
    elif kind=='fixed packs of views and likes':  # sellers' round packs: same number added to each chosen video, likes 2-5% of the pack
        u=v[v.new].groupby('g').views.median();p=v.g.map((u*np.exp(r.uniform(np.log(1.5),np.log(5),len(g)))).pipe(lambda x:10**np.floor(np.log10(x))*np.ceil(x/10**np.floor(np.log10(x)))));m=v.new&(z<U(.25,.7));n0=v.likes.copy();mul(v,m,((v.views+p)/v.views)[m]);v.loc[m,'likes']=(n0+p*v.g.map(pd.Series(r.uniform(.02,.05,len(g)),g)))[m].round()
    elif kind=='views, likes and comments all bought': k=U(3,6);n0,c0=v.likes.copy(),v.comments.copy();m=v.k<U(20,120);mul(v,m,(k*jit)[m]);v.loc[m,'likes']=(n0*k)[m].round();v.loc[m,'comments']=(c0*k)[m].round()
    return v
SEEN=['views on some videos','views on all recent videos','views on the latest videos','views on every video ever','likes on recent videos','likes on some videos','subscribers','package of views and likes','package of views and likes 2']
UNSEEN=['views with some likes added','fixed packs of views and likes','views, likes and comments all bought','views growing slowly','views on every fifth video','views and subscribers']
PAR=dict(objective='binary',learning_rate=.04,num_leaves=15,min_child_samples=30,feature_fraction=.5,bagging_fraction=.8,bagging_freq=1,lambda_l2=5,verbose=-1,num_threads=4,seed=0)
def cols(F): return [c for c in F.columns if c not in('creator_id','kind','y','n')]
def base():
    v=load();from checks import returning
    r=returning();ok=r.returning_share.notna();y=np.log(r.returning_share+.01);X=np.c_[np.ones(len(r)),np.log(r.commenters),np.log(r.commenters)**2];r=pd.Series(y-X@np.linalg.lstsq(X,y,rcond=None)[0],r.index)
    v['returning']=v.creator_id.map(r);v['mood']=v.creator_id.map(pd.read_csv(OUT+'mood.csv').set_index('creator_id').mood);v=v.join(shorts()[['s_like','s_comment','s_views']],on='creator_id')
    ids=np.sort(v.creator_id.unique());R=np.random.default_rng(11);hold=set(R.choice(ids,len(ids)//4,replace=False));fold=pd.Series(R.integers(0,5,len(ids)),ids);v['g']=v.creator_id;return v,fold,hold
if __name__=='__main__':
    v,fold,hold=base();M=fit_expected(v,fold);R=np.random.default_rng(5);old=pd.read_csv(OUT+'number_checks.csv').set_index('creator_id').numbers
    real=feats(gaps(v,M,fold));real['y']=0;real['kind']='real';T=[real]
    tr=v[~v.creator_id.isin(hold)&v.creator_id.map(old).isin(['looks normal','cannot check'])]
    for kind in SEEN:
        F=feats(gaps(plant(tr,kind,R),M,fold));F['y']=1;F['kind']=kind;T.append(F)
    A=pd.concat(T);A.to_pickle(C+'det_train.pkl');pickle.dump((M,fold,hold),open(C+'det_models.pkl','wb'))
    print(A.kind.value_counts().to_dict())
