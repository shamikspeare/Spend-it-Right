import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('views_shorts',__file__)
import pandas as pd,numpy as np
r=pd.read_csv('reread_28dec.csv');d=pd.read_csv(f'{paths.RAW}indian_shorts.csv',usecols=['video_id','creator_id','niche','views','age_days','collected_at']).merge(r,on='video_id')
d['dt']=(d.t2-pd.to_datetime(d.collected_at,utc=True).astype('int64')/ (1e9 if pd.to_datetime(d.collected_at,utc=True).astype('int64').iloc[0]>1e17 else 1e6 if pd.to_datetime(d.collected_at,utc=True).astype('int64').iloc[0]>1e14 else 1))/86400
print(len(d),d.dt.describe().round(3).to_dict());d=d[(d.views>=200)&(d.dt>.3)&(d.v2>0)];d['g']=np.log(d.v2/d.views)/d.dt;d['a']=(d.age_days+d.dt/2)
d['bin']=pd.cut(d.a,[3,4,5,6,7,8,10,12,15,20,25,30,41]);print(d.groupby('bin',observed=True).g.describe(percentiles=[.1,.5,.9]).round(4).to_string())
m=d.groupby(d.a.round()).g.agg(['mean','std']);m=m[(m.index>=3)&(m.index<=40)];sm=m.rolling(3,center=True,min_periods=1).mean()
for a in(5,7,10,14,21):
    s=sm[(sm.index>=a)&(sm.index<30)];print('day',a,'share of day-30 views',round(np.exp(-s['mean'].sum()),3),'sd if pace persists',round(s['std'].sum(),3),'sd if independent',round(np.sqrt((s['std']**2).sum()),3))
sm.to_csv('growth_curve.csv')
