import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('categories',__file__)
# Sort every video into one category. Trained on titles that clearly name one category; used on all.
import sys;sys.path.insert(0,f"{paths.work('categories')}")
from app.agents.trend_scout.category_tree import *;import pandas as pd,numpy as np,time
from sklearn.linear_model import SGDClassifier;from sklearn.feature_extraction.text import HashingVectorizer
from scipy.sparse import hstack,csr_matrix
t0=time.time();V=np.load(f"{paths.work('categories')}V.npy");d=pd.read_csv(f'{paths.RAW}indian_videos_5y.csv',usecols=['creator_id','title','tags','niche','age_days','collected_at','views','usual_views_before','upload_date_ist'],low_memory=False)
d['t']=(pd.to_datetime(d.collected_at,utc=True).dt.tz_localize(None)-pd.Timestamp('2021-12-27')).dt.total_seconds()/86400-d.age_days;d=d.sort_values(['creator_id','t']).reset_index(drop=True)
tl=d.title.fillna('').str.lower();H=np.stack([tl.str.contains(r,regex=True).values for *_,r in CATS],1);one=H.sum(1)==1;lab=np.where(one,H.argmax(1),-1);print('clear titles',one.sum(),np.bincount(lab[one],minlength=len(CATS)).tolist())
tx=(d.title.fillna('')+' '+d.tags.fillna('').str.replace('|',' ',regex=False).str[:200])
T=HashingVectorizer(n_features=2**18,ngram_range=(1,2),token_pattern=r"(?u)[^\W_][\w\u0900-\u0d7f]+",alternate_sign=False).transform(tx)
# creator context: share of the creator's clear titles per category (leaves out the video itself)
cid=d.creator_id.astype('category').cat.codes.values;C=np.zeros((cid.max()+1,len(CATS)));np.add.at(C,(cid[one],lab[one]),1);P=C[cid];P[np.where(one)[0],lab[one]]-=1;P=(P/(P.sum(1,keepdims=True)+3)).astype('float32')
X=hstack([csr_matrix(V*2),T,csr_matrix(P)]).tocsr();rg=np.random.default_rng(0);tr=np.concatenate([rg.permutation(np.where(lab==k)[0])[:3000] for k in range(len(CATS))])
m=SGDClassifier(loss='log_loss',alpha=3e-6,max_iter=12,class_weight='balanced',n_jobs=4,random_state=0).fit(X[tr],lab[tr])
Q=np.vstack([m.predict_proba(X[i:i+50000]) for i in range(0,len(d),50000)]).astype('float32');np.save(f"{paths.work('categories')}Q.npy",Q);d['cat']=Q.argmax(1);d['p']=Q.max(1);d.drop(columns=['tags','collected_at']).to_pickle(f"{paths.work('categories')}d.pkl");print(round(time.time()-t0),'s',d.p.describe().round(2).to_dict())
