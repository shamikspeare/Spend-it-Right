"""Gives every Short its own category, with the same 49 categories: learned from long-video titles that clearly name one category, applied to Shorts titles and tags."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('planner_tests',__file__)
import sys;sys.path.insert(0,f"{paths.work('planner_tests')}final")
from app.agents.trend_scout.category_tree import CATS;import pandas as pd,numpy as np
from sklearn.linear_model import SGDClassifier;from sklearn.feature_extraction.text import HashingVectorizer;from scipy.sparse import hstack,csr_matrix;from model2vec import StaticModel
W=f"{paths.work('planner_tests')}";pm=StaticModel.from_pretrained('minishlab/potion-multilingual-128M');T=HashingVectorizer(n_features=2**18,ngram_range=(1,2),token_pattern=r"(?u)[^\W_][\w\u0900-\u0d7f]+",alternate_sign=False)
f=lambda d:d.title.fillna('')+' '+d.tags.fillna('').str.replace('|',' ',regex=False).str[:200]
def lab(d):
    t=d.title.fillna('').str.lower();H=np.stack([t.str.contains(r,regex=True).values for *_,r in CATS],1);return np.where(H.sum(1)==1,H.argmax(1),-1)
c=pd.read_csv(paths.RAW+'indian_videos_5y.csv',usecols=['creator_id','title','tags']);s=pd.read_csv(paths.RAW+'indian_shorts.csv',usecols=['video_id','creator_id','title','tags','upload_date_ist','views','likes','comments','age_days'])
a,b=lab(c),lab(s);rg=np.random.default_rng(0);n=len(CATS);codes=pd.Index(c.creator_id.unique()).union(s.creator_id.unique())
C=np.zeros((len(codes),n));i=codes.get_indexer(c.creator_id);j=codes.get_indexer(s.creator_id);np.add.at(C,(i[a>=0],a[a>=0]),1);np.add.at(C,(j[b>=0],b[b>=0]),1)
def prior(ix,l):
    P=C[ix].copy();o=np.flatnonzero(l>=0);P[o,l[o]]-=1;return (P/(P.sum(1,keepdims=True)+3)).astype('float32')
tr=np.concatenate([rg.permutation(np.flatnonzero(a==k))[:2500] for k in range(n)])
def X(d,ix,l):
    t=f(d);e=pm.encode(t.tolist());e=e/np.maximum(np.linalg.norm(e,axis=1,keepdims=True),1e-6);return hstack([csr_matrix(e*2),T.transform(t),csr_matrix(prior(ix,l))]).tocsr()
m=SGDClassifier(loss='log_loss',alpha=3e-6,max_iter=12,class_weight='balanced',n_jobs=2,random_state=0).fit(X(c.iloc[tr],i[tr],a[tr]),a[tr])
p=np.vstack([m.predict_proba(X(s.iloc[k:k+40000],j[k:k+40000],b[k:k+40000])) for k in range(0,len(s),40000)]);s['cat']=np.where(p.max(1)>.5,p.argmax(1),-1);s['p']=p.max(1)
# titles hidden from the regex would be an easier check; here: agreement on Shorts whose own title clearly names one category
o=b>=0;print('Shorts',len(s),'sorted',(s.cat>=0).mean().round(3),'agrees with clear titles',(s.cat.values[o]==b[o]).mean().round(3));print(pd.Series([CATS[k][1] for k in s.cat[s.cat>=0]]).value_counts().head(12).to_dict())
s.drop(columns=['tags']).to_pickle(W+'shorts_cat.pkl')
