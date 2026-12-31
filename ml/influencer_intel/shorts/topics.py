import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('views_shorts',__file__)
import pandas as pd,numpy as np,time
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.cluster import MiniBatchKMeans
t0=time.time()
d=pd.read_csv(f'{paths.RAW}indian_shorts.csv',low_memory=False,usecols=['creator_id','niche','upload_date_ist','upload_hour_ist','duration_sec','title','tags','paid_promotion','views','likes','comments','age_days','collected_at'])
end=pd.to_datetime(d.collected_at,utc=True).dt.tz_localize(None);d['t']=(end-pd.Timestamp('2021-12-27')).dt.total_seconds()/86400-d.age_days
d=d.sort_values(['creator_id','t']).reset_index(drop=True)
d=d[d.upload_date_ist>='2025-04-01'].reset_index(drop=True);T1=(pd.Timestamp('2026-08-01')-pd.Timestamp('2021-12-27')).days
tok=r"(?u)[^\W\d_][\w\u0900-\u0d7f]+"
tx=d.title.fillna('')+' '+d.title.fillna('')+' '+d.tags.fillna('').str.replace('|',' ').str[:300]
v=TfidfVectorizer(min_df=15,max_df=.1,max_features=40000,token_pattern=tok,sublinear_tf=True,dtype=np.float32)
v.fit(tx[d.t<T1].sample(frac=1,random_state=0));M=v.transform(tx)
s=TruncatedSVD(100,n_iter=3,random_state=0).fit(M[(d.t<T1).values]);X=s.transform(M).astype('float32');X/=np.linalg.norm(X,axis=1,keepdims=True)+1e-6
km=MiniBatchKMeans(100,batch_size=4096,n_init=2,random_state=0).fit(X[(d.t<T1).values]);d['topic']=km.labels_ if len(km.labels_)==len(d) else km.predict(X)
np.save('X.npy',X);d.drop(columns=['title','tags','collected_at']).to_pickle('v.pkl')
print(M.shape,round(time.time()-t0));voc=np.array(v.get_feature_names_out())
for k in range(0,100,9):
    m=np.asarray(M[(d.topic==k).values].mean(0)).ravel();print(k,(d.topic==k).sum(),d[d.topic==k].creator_id.nunique(),' '.join(voc[m.argsort()[::-1][:8]]))
