"""usage: build2.py DIR PLANNING_DATE SETTLE_DAYS. One row = creator x planning date. Views of videos younger than 30 days on that date are blurred by how uncertain their final count still was (growth_curve.csv), so nothing sharper than a real observer would have is used."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('views_shorts',__file__)
import sys,numpy as np,pandas as pd
dr,TD,SET=sys.argv[1],sys.argv[2],int(sys.argv[3]);NS=(1,5,10,15);WIN=60;MINH=10
d=pd.read_pickle(dr+'/v.pkl');X=np.load('X.npy')
a=pd.read_csv(f'{paths.RAW}indian_shorts.csv',usecols=['upload_date_ist','creator_id','age_days','category','audio_language','collected_at'],low_memory=False);a=a[a.upload_date_ist>='2025-04-01'].reset_index(drop=True);a['t']=(pd.to_datetime(a.collected_at,utc=True).dt.tz_localize(None)-pd.Timestamp('2021-12-27')).dt.total_seconds()/86400-a.age_days
a=a.sort_values(['creator_id','t']).reset_index(drop=True);assert np.allclose(a.age_days,d.age_days)
t=d.t.values;V=d.views.values.astype(float);PV=d.pub_views.values.astype(float);Y=np.log(V+1);DU=np.log(d.duration_sec.values);LK=d.likes.values.astype(float);CM=np.nan_to_num(d.comments.values.astype(float));PP=d.paid_promotion.fillna(False).astype(float).values;TP=d.topic.values;AG=d.age_days.values;LU=d.logU.values
CAT=a.category.fillna('unknown').astype(str).values;LAN=a.audio_language.fillna('unknown').astype(str).values;NI=d.niche.values
AX,SX=np.array([0,7,10,14,21,30.]),np.array([.6,.388,.304,.238,.147,0]);rng=np.random.default_rng(0)
base=pd.Series(Y).groupby(d.creator_id.values).transform(lambda s:s.shift(1).rolling(30,min_periods=8).median()).values;lift=np.clip(Y-base,-2.5,2.5);ok=np.isfinite(lift);K=TP.max()+1
def shr(m):
    n=np.bincount(TP[m],minlength=K);s=np.bincount(TP[m],weights=lift[m],minlength=K);g=lift[m].mean();return (s+30*g)/(n+30)-g
TEST=(pd.Timestamp(TD)-pd.Timestamp('2021-12-27')).days-5.5/24;DS=[TEST-30*k for k in range(19)]
MR={D:shr(ok&(t<D-SET)&(t>=D-90-SET)) for D in DS};ML={D:shr(ok&(t<D-SET)&(t>=D-760)) for D in DS}
# Kalman filter: hidden level + direction, updated after each video; big surprises are damped
QL,QS,PHI=float(.0035),float(2e-6),.985
def kstep(st,dt,y,r):
    m,s,P11,P12,P22=st;f=PHI**dt;h=(1-f)/(1-PHI) if dt>0 else 0
    m=m+h*s;s=f*s;P11=P11+2*h*P12+h*h*P22+QL*dt;P12=f*(P12+h*P22);P22=f*f*P22+QS*dt
    if y is None:return (m,s,P11,P12,P22)
    S=P11+r;e=y-m;z=abs(e)/np.sqrt(S);w=1 if z<1.8 else 1.8/z;S=P11+r/w;K1,K2=P11/S,P12/S
    return (m+K1*e,s+K2*e,P11*(1-K1),P12*(1-K1),P22-K2*P12)
R=[]
for c,ix in d.groupby('creator_id',sort=False).indices.items():
    ix=np.arange(ix[0],ix[-1]+1);T=t[ix];y=Y[ix];dif=np.diff(y);r0=np.clip(np.median(np.abs(dif))**2*1.1,.04,2.5) if len(y)>5 else .5
    st=[None]*(len(ix)+1);m0=np.median(y[:8]);cur=(m0,0.,.5,0.,1e-5);st[0]=(cur,T[0])
    for i in range(len(ix)):cur=kstep(cur,T[i]-st[i][1],y[i],r0);st[i+1]=(cur,T[i])
    for D in DS:
        n=np.searchsorted(T,D);k=np.searchsorted(T,D-SET);k30=np.searchsorted(T,D-30)
        if k<MINH or n>=len(ix) or D-T[k-1]>365 or T[n]>D+WIN or AG[ix[n]]<30:continue
        h=ix[:k];yy=y[:k].copy();sd=np.interp(D-T[k30:k],AX,SX);yy[k30:]+=rng.normal(0,1,k-k30)*sd;v=np.exp(yy)-1;th=T[:k]
        r=dict(creator_id=c,niche=NI[ix[0]],D=D)
        for m in(3,5,10,15,30,100):r[f'med{m}']=np.median(yy[-m:]);r[f'avg{m}']=np.log(max(v[-m:].mean(),0)+1)
        pv=np.exp(yy)*(PV[h]+1)/(V[h]+1)-1
        for m in(5,10,15):r[f'pub_avg{m}']=np.log(max(pv[-m:].mean(),0)+1)
        r['pub_med10']=np.median(np.log(np.maximum(pv[-10:],0)+1));r['pub_eng10']=np.log((np.nansum(LK[h][-10:])+CM[h][-10:].sum()+1)/(PV[h][-10:].sum()+1))
        def w(a_,b_):
            z=yy[(th>=D-b_)&(th<D-a_)];return np.median(z) if len(z)>=3 else np.nan
        r['q0']=w(SET,37);r['q1']=w(30,120);r['q2']=w(120,210);r['yr1']=w(SET,395);r['yr2']=w(395,760);r['yr3']=w(760,1500)
        roll=pd.Series(yy).rolling(10).median().values[9:];r['peak']=roll.max();r['since_peak']=D-th[9+int(roll.argmax())];r['low']=roll[-50:].min()
        z=yy[-20:];tz=(th[-20:]-th[-1])/30;r['slope']=np.polyfit(tz,z,1)[0] if np.ptp(tz)>.3 else 0.
        m30=np.median(yy[-30:]);r['sd10']=yy[-10:].std();r['sd30']=yy[-30:].std();r['hit']=(yy[-30:]>m30+np.log(3)).mean();r['flop']=(yy[-30:]<m30-np.log(3)).mean();r['max30']=yy[-30:].max();r['last']=yy[-1]
        cur,tc=st[k30]
        for i in range(k30,k):cur=kstep(cur,T[i]-tc,yy[i],r0+sd[i-k30]**2);tc=T[i]
        cur=kstep(cur,D+7-tc,None,0);r['kf']=cur[0];r['kf_dir']=cur[1]*30;r['kf_sd']=np.sqrt(cur[2]);r['kf_noise']=np.sqrt(r0)
        A=T[:n];r['up30']=(A>=D-30).sum();r['up90']=(A>=D-90).sum();r['up365']=(A>=D-365).sum();r['since_upload']=D-A[-1];ga=np.diff(A[A>=D-365]);r['maxgap']=ga.max() if len(ga) else 365.
        er=np.log((LK[h]+CM[h]+1)/(V[h]+1));lr=np.log((CM[h]+1)/(V[h]+1))
        for nm,e in(('er',er),('cr',lr)):
            q30=e[-30:];q30=q30[np.isfinite(q30)];q10=e[-10:];q10=q10[np.isfinite(q10)];r[nm+'10']=np.median(q10) if len(q10)>=3 else np.nan;r[nm+'30']=np.median(q30) if len(q30)>=5 else np.nan
        r['eng_avg10']=np.log((LK[h][-10:].sum()+CM[h][-10:].sum()+1)/(V[h][-10:].sum()+1))
        u=ix[max(0,n-30):n];r['dur30']=np.median(DU[u]);r['dur_shift']=np.median(DU[u][-5:])-r['dur30'];r['dur_sd']=DU[u].std();r['paid30']=PP[u].mean()
        q,ct=np.unique(CAT[u],return_counts=True);r['category']=q[ct.argmax()];q,ct=np.unique(LAN[u],return_counts=True);r['language']=q[ct.argmax()]
        r['u_topic_now']=MR[D][TP[u]].mean();r['u_topic_long']=ML[D][TP[u]].mean();r['u_topic_n']=len(np.unique(TP[u]))/len(u)
        hh=h[-150:];yh=yy[-150:];zz=np.clip(yh-pd.Series(yh).rolling(31,center=True,min_periods=5).median().values,-2.5,2.5)
        Smax=X[ix[n:n+15]]@X[hh].T;mc=X[hh].mean(0)
        for N in NS:
            e=n+N
            if e>len(ix) or T[e-1]>D+WIN or AG[ix[n:e]].min()<30:break
            nx=ix[n:e];p=f'N{N}_';r[p+'last']=T[e-1];r[p+'y']=np.log(V[nx].mean()+1);r[p+'pub']=np.log(PV[nx].mean()+1);r[p+'logU']=np.average(LU[nx],weights=V[nx]+1);g=(LK[nx].sum()+CM[nx].sum()+1);r[p+'eng']=np.log(g/(V[nx].sum()+1));r[p+'engpub']=np.log(g/(PV[nx].sum()+1))
            r[p+'logUplan']=LU[nx].mean()
            dn=DU[nx];md=np.median(DU[u]);r[p+'dur']=dn.mean()-md;r[p+'durmin']=dn.min()-md;w_=np.exp(-((DU[hh][None]-dn[:,None])/.35)**2);r[p+'durlift']=((w_*zz).sum(1)/(w_.sum(1)+3)).mean()
            S=Smax[:N];w_=np.exp((S-1)/.15);r[p+'toplift']=((w_*zz).sum(1)/(w_.sum(1)+.5)).mean();r[p+'topmax']=S.max(1).mean();r[p+'topfit']=(X[nx]@mc).mean();r[p+'topic_now']=MR[D][TP[nx]].mean();r[p+'topic_long']=ML[D][TP[nx]].mean()
        R.append(r)
E=pd.DataFrame(R);m=E.q1.fillna(E.yr1)-E.yr1;E['niche_mom']=m.groupby([E.D,E.niche]).transform('median');E['k']=((TEST-E.D)/30).round().astype(int);E.to_pickle(dr+'/e.pkl')
print(E.shape,{N:int(E[E.k==0][f'N{N}_y'].notna().sum()) for N in NS if f'N{N}_y' in E})
