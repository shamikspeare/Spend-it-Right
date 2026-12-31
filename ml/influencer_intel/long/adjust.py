"""usage: adjust.py PLANNING_DATE measured|published|none OUTDIR
Puts all views on the old counting scale: views / uplift. The uplift uses only videos settled by the planning date (measured), or Agentio's 4 Sep 2026 figures (published)."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('views_long',__file__)
import sys,os,numpy as np,pandas as pd
from sklearn.linear_model import Ridge
D,mode,out=pd.Timestamp(sys.argv[1]),sys.argv[2],sys.argv[3];mode2='level' if mode=='level' else '';mode='measured' if mode=='level' else mode;os.makedirs(out,exist_ok=True)
d=pd.read_pickle('v.pkl').reset_index(drop=True);d['w']=pd.to_datetime(d.upload_date_ist);d['pub_views']=d.views
PUB={'Education and science':63,'Entertainment and comedy':60,'Food':59,'Beauty and fashion':57,'Lifestyle and vlogs':57,'Gaming':56,'Health and fitness':52,'Tech':46}  # % of public views that were engaged; finance and travel use the overall 330/549
d['band']=pd.cut(d.duration_sec,[180,300,480,600,900,1200,1800,1e9],labels=list('abcdefg')).astype(str)
q=(d.likes>=10)&(d.views>=200);lr=np.log(d.likes.where(q)/d.views)
isp=(d.w>='2026-01-01')&(d.w<'2026-07-01');ref=lr[isp].groupby(d.creator_id).agg(['median','count']);ref=ref[ref['count']>=8]['median']
lb=(lr-d.creator_id.map(ref))[isp].groupby(d.band).median()
u=d.creator_id.map(ref)+d.band.map(lb)-lr                      # log uplift seen on one video
size=np.log(d[isp].groupby('creator_id').views.median()).reindex(d.creator_id).values;size=pd.Series(np.where(np.isfinite(size),size,np.nanmedian(size)),d.index)
if mode=='measured':
    fit=(d.w>='2026-08-28')&(d.w<=D-pd.Timedelta(days=int(os.environ.get('SET','7'))))&u.notna()
    G=pd.concat([pd.get_dummies(d[c].astype(str),prefix=c,dtype='float32') for c in('niche','band','topic')]+[((size-size.mean())/size.std()).rename('size').astype('float32')],axis=1)
    m=Ridge(20).fit(G[fit],u[fit].clip(-1,2.5));g=pd.Series(m.predict(G),d.index)
    r=(u-g)[fit].groupby(d.creator_id[fit]).agg(['median','count']);own=(r['median']*r['count']/(r['count']+3)).reindex(d.creator_id).fillna(0).values
    
    # likes also dipped a little on their own, so match the overall level to the jump actually seen in views (same creators, videos settled by D)
    y=np.log(d.views+1);a=y[(d.w>='2026-05-01')&(d.w<'2026-07-15')].groupby(d.creator_id).agg(['median','count']);b=(y-(g+own))[fit].groupby(d.creator_id[fit]).agg(['median','count'])
    j=a[a['count']>=4].join(b[b['count']>=4],lsuffix='a',rsuffix='b',how='inner');shift=float((j.medianb-j.mediana).median()) if mode2=='level' else 0.;print('level shift',round(shift,3),'creators',len(j))
    U=(g+own+shift).clip(0,1.8);print('fitted on',int(fit.sum()),'videos',d[fit].creator_id.nunique(),'creators; median uplift',round(float(np.exp(U[fit].median())),2))
    print({k:round(float(np.exp(v)),2) for k,v in U[fit].groupby(d.niche[fit]).median().items()})
elif mode=='published':U=np.log(d.niche.map({k:100/v for k,v in PUB.items()}).fillna(549/330))
else:U=pd.Series(0.,d.index)
# videos from before 24 Aug kept collecting some new-rule views: share of the uplift by upload day, measured across creators
day=u.groupby(d.w).median();full=day[(day.index>='2026-08-31')&(day.index<'2026-09-28')].median();phi=(day/full).rolling(5,center=True,min_periods=1).median().clip(0,1)
phi[phi.index<'2026-07-15']=0;phi[phi.index>='2026-08-28']=1;ph=d.w.map(phi).fillna(0)
if mode=='none':ph=ph*0
d['logU']=U;d['m']=np.exp(U*ph);d['views']=d.pub_views/d.m
d.drop(columns=['band','w','m']).to_pickle(out+'/v.pkl')
