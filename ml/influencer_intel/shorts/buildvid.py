"""One row per upcoming video (up to 15 per creator and date): this lets the model learn from ~10x more results."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('views_shorts',__file__)
import sys,numpy as np,pandas as pd
dr,SET=sys.argv[1],7;d=pd.read_pickle(dr+'/v.pkl');X=np.load('X.npy');E=pd.read_pickle(dr+'/e.pkl')[['creator_id','D']].reset_index(drop=True)
t=d.t.values;Y=np.log(d.views.values+1.);PY=np.log(d.pub_views.values+1.);DU=np.log(d.duration_sec.values);TP=d.topic.values;AG=d.age_days.values;LU=d.logU.values
base=pd.Series(Y).groupby(d.creator_id.values).transform(lambda s:s.shift(1).rolling(30,min_periods=8).median()).values;lift=np.clip(Y-base,-2.5,2.5);ok=np.isfinite(lift);K=TP.max()+1
def shr(m):
    n=np.bincount(TP[m],minlength=K);s=np.bincount(TP[m],weights=lift[m],minlength=K);g=lift[m].mean();return (s+30*g)/(n+30)-g
DS=E.D.unique();MR={D:shr(ok&(t<D-SET)&(t>=D-90-SET)) for D in DS};ML={D:shr(ok&(t<D-SET)&(t>=D-760)) for D in DS}
gi={c:(g[0],g[-1]+1) for c,g in d.groupby('creator_id',sort=False).indices.items()};out=[]
rng=np.random.default_rng(1);AX,SX=np.array([0,7,10,14,21,30.]),np.array([.6,.388,.304,.238,.147,0])
for i,(c,D) in enumerate(zip(E.creator_id.values,E.D.values)):
    a,b=gi[c];T=t[a:b];n=np.searchsorted(T,D);k=np.searchsorted(T,D-SET);e=n
    while e<len(T) and e<n+15 and T[e]<=D+60 and AG[a+e]>=30:e+=1
    nx=np.arange(a+n,a+e);h=np.arange(a+max(0,k-200),a+k);yh=Y[h]+rng.normal(0,1,len(h))*np.interp(D-t[h],AX,SX)
    z=np.clip(yh-pd.Series(yh).rolling(31,center=True,min_periods=5).median().values,-2.5,2.5);rec=.5**((D-t[h])/365);u=np.arange(a+max(0,n-30),a+n);md=np.median(DU[u])
    S=X[nx]@X[h].T;w1=np.exp((S-1)/.15)*rec;w2=np.exp((S-1)/.05)*rec;wd=np.exp(-((DU[h][None]-DU[nx][:,None])/.3)**2)*rec
    # level of similar videos relative to the current level, not detrended: picks up series that run hot now
    lev=np.median(yh[-30:]);r5=yh-lev;j3=np.argsort(-S,1)[:,:5];sim=np.take_along_axis(S,j3,1)
    out.append(np.column_stack([np.full(len(nx),i),np.arange(len(nx)),nx,DU[nx]-md,DU[nx],(wd*z).sum(1)/(wd.sum(1)+2),(w1*z).sum(1)/(w1.sum(1)+.4),(w2*z).sum(1)/(w2.sum(1)+.15),w2.sum(1),S.max(1),X[nx]@X[h].mean(0),(np.clip(r5[j3],-2.5,2.5)*sim).sum(1)/(sim.sum(1)+.5),MR[D][TP[nx]],ML[D][TP[nx]]]))
W=pd.DataFrame(np.vstack(out),columns='row j vid v_dur v_len v_durlift v_top v_series v_seriesn v_topmax v_topfit v_near5 v_now v_long'.split());W['row']=W.row.astype(int);vi=W.vid.astype(int).values
for q in range(16):W[f'z{q}']=X[vi,q]
W['y']=Y[vi];W['pub']=PY[vi];W['logU']=LU[vi];W['tt']=t[vi];W.to_pickle(dr+'/w.pkl');print(W.shape)
