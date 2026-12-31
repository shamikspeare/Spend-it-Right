import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('categories',__file__)
import re,time,sys;sys.path.insert(0,f'{paths.HERE}/trend_scout')
from app.agents.influencer_intel.video_model import *;from topics import T as TT
import warnings;warnings.filterwarnings('ignore');t0=time.time();M=TM('oct');d=M.d
a=pd.read_csv(f'{paths.RAW}indian_videos_5y.csv',usecols=['creator_id','title','age_days','collected_at'],low_memory=False);a['t']=(pd.to_datetime(a.collected_at,utc=True).dt.tz_localize(None)-pd.Timestamp('2021-12-27')).dt.total_seconds()/86400-a.age_days
a=a.sort_values(['creator_id','t']).reset_index(drop=True);assert (a.creator_id.values==d.creator_id.values).all();tx=a.title.fillna('').str.lower()
Z={k:tx.str.contains(p,regex=True).values for k,p in []};Z=dict(np.load('tags_cat.npz'))
# 1. does the frozen model reproduce the published next-1 predictions?
cs=[c for c in M.rows.index if pd.notna(M.rows.loc[c,'N1_y'])];R=[];fs=[]
for c in cs:
    x,y=M.gi[c];n=x+np.searchsorted(M.t[x:y],M.D);fs.append(M.feats(c,np.asarray(M.X[n:n+1]),M.DU[n:n+1],M.TP[n:n+1]))
p=M.predict(fs)+M.rows.loc[cs,'N1_logUplan'].values;P=pd.read_csv('predictions_28oct.csv').query("target=='views' and next_videos==1").set_index('creator_id').loc[cs]
print('vs published next-1: corr',np.corrcoef(p,np.log(P.predicted))[0,1].round(4),'mean gap',np.abs(p-np.log(P.predicted)).mean().round(3),'| error mine',np.abs(p-np.log(P.actual)).mean().round(3),'published',np.abs(np.log(P.predicted/P.actual)).mean().round(3),round(time.time()-t0))
# 2. topic known only by name: creator's real videos on that topic in the 60 days after the date
rg=np.random.default_rng(0);fs=[];I=[];hist=M.t<M.D;ni=d.niche.values;cid=d.creator_id.values
for k,z in Z.items():
    pool=np.where(z&hist&(M.t>M.D-730))[0]
    for i in np.where(z&(M.t>=M.D)&(M.t<=M.D+30)&(d.age_days.values>=30))[0]:
        c=cid[i]
        if c not in M.rows.index:continue
        x,y=M.gi[c];n=x+np.searchsorted(M.t[x:y],M.D);j=i-n
        if j>=8:continue
        q=pool[cid[pool]!=c];qn=q[ni[q]==ni[i]];q=qn if len(qn)>=10 else q
        if len(q)<10:continue
        q=rg.choice(q,min(12,len(q)),replace=False);own=np.arange(max(x,n-12),n)
        for kind,V,du,tp in(('real title',np.asarray(M.X[i:i+1]),M.DU[i:i+1],M.TP[i:i+1]),('topic name only',np.asarray(M.X[np.sort(q)]),None,M.TP[np.sort(q)]),('no topic',np.asarray(M.X[own]),None,M.TP[own])):
            f=M.feats(c,V,du,tp,0 if kind!='real title' else j);fs.append(f);I+=[(k,c,i,kind)]*len(f)
print('rows',len(I),round(time.time()-t0));p=M.predict(fs);r=pd.DataFrame(I,columns=['topic','c','i','kind']);r['p']=p;r=r.groupby(['topic','c','i','kind']).p.mean().unstack()
r['y']=M.Y[r.index.get_level_values('i')];r['b']=M.rows.loc[r.index.get_level_values('c'),'b'].values;r['pt']=r.index.get_level_values('topic')
r.to_pickle('bt_cat.pkl');E=pd.DataFrame({k:np.abs(r.y-r[k]) for k in['real title','topic name only','no topic','b']});print(len(r),'videos',r.index.get_level_values('c').nunique(),'creators',E.mean().round(4).to_dict())
g=E.groupby('c').agg(['sum','count']);cs=g.index;B=np.random.default_rng(1).integers(0,len(cs),(3000,len(cs)))
for k in['no topic','b']:
    x=(E[k]-E['topic name only']).groupby('c').sum().values;w=E[k].groupby('c').sum().values;v=x[B].sum(1)/w[B].sum(1);print('topic name beats',k,'by pct',(100*x.sum()/w.sum()).round(2),(100*np.quantile(v,[.025,.975])).round(2))
print('topic effect spread (log)',(r['topic name only']-r['no topic']).std().round(3),'corr with real leftover',np.corrcoef(r['topic name only']-r['no topic'],r.y-r['no topic'])[0,1].round(3))
