"""Audience mood from the top 100 comments of the past year (about 17 top comments from each of up to 6 videos, 2 months apart).
Model: letter pieces + potion meaning vectors, taught by Yama's labels on 5,000 of our comments and 3,190 Hinglish comments labelled by people. Recent months count more (half-life 4 months).
usage: mood.py DATE OUT  -> only videos uploaded and comments written before DATE"""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('planner_tests',__file__)
import json,gzip,sys,os,numpy as np,pandas as pd
from model2vec import StaticModel
from sklearn.feature_extraction.text import HashingVectorizer,TfidfTransformer
from sklearn.linear_model import LogisticRegression
from scipy.sparse import hstack,vstack,csr_matrix
P=f"{paths.work('comments')}";W=f"{paths.work('planner_tests')}"
pm=StaticModel.from_pretrained('minishlab/potion-multilingual-128M');hv=HashingVectorizer(analyzer='char_wb',ngram_range=(1,4),n_features=2**18,norm=None,alternate_sign=False);tf=TfidfTransformer(sublinear_tf=True)
def mat(t,fit=False):
    h=hv.transform(t);h=tf.fit_transform(h) if fit else tf.transform(h);e=pm.encode(list(t));e=e/np.maximum(np.linalg.norm(e,axis=1,keepdims=True),1e-6);return hstack([h,csr_matrix(e*1.5)]).tocsr()
if not os.path.exists(W+'top/scored.pkl'):
    L=pd.DataFrame({y[1]:y[2] for y in map(json.loads,open(paths.work('campaign_auditor')+'yama_labels.jsonl')) if y[0]=='mood'}).T;need=set(L.index)
    T={f"{d['v']}:{i}":k[4][:300] for d in map(json.loads,gzip.open(P+'comments_2026-12-28.jsonl.gz','rt')) for i,k in enumerate(d['k']) if f"{d['v']}:{i}" in need};L=L.loc[[i for i in L.index if i in T]]
    Y=pd.DataFrame(dict(pos=L.positive,neu=L.neutral+L.spam,neg=L.criticism+L.hate));Y=Y.div(Y.sum(1),axis=0);h=pd.read_csv(W+'ext/hing.csv').dropna(subset=['comment','sentiment']).drop_duplicates('comment');H=pd.get_dummies(h.sentiment)[['Positive','Neutral','Negative']].astype(float).values
    A=np.vstack([Y.values,H]);w=np.ones(len(A));m=np.arange(len(A))>=len(Y);w[m]=(A[m]*(np.array([.42,.46,.12])/A[m].mean(0))).sum(1);X=mat([T[i] for i in L.index]+h.comment.str.slice(0,300).tolist(),True);U=(A*w[:,None]).T.ravel();j=U>.03
    M=LogisticRegression(C=3,max_iter=120,tol=1e-3).fit(vstack([X]*3).tocsr()[j],np.repeat(np.arange(3),len(A))[j],sample_weight=U[j])
    R=[(d['c'],d['v'],d['u'],i,k[0][:10],k[1],k[2][:300]) for d in map(json.loads,open(W+'top/top.jsonl')) for i,k in enumerate(d['k']) if len(k[2].strip())>1]
    c=pd.DataFrame(R,columns='c v u rank t likes text'.split());q=np.vstack([M.predict_proba(mat(c.text.iloc[i:i+60000])) for i in range(0,len(c),60000)]);c['pos'],c['neg']=q[:,0],q[:,2];c.drop(columns='text').to_pickle(W+'top/scored.pkl')
c=pd.read_pickle(W+'top/scored.pkl');D=pd.Timestamp(sys.argv[1]);c=c[(pd.to_datetime(c.t)<D)&(pd.to_datetime(c.u)<D)]
c=c.sort_values(['c','v','rank']).copy();c['r']=c.groupby('v').cumcount();c=c[c.r<max(17,1)];c['s']=c.pos-1.25*c.neg
v=c.groupby(['c','v','u']).agg(s=('s','mean'),neg=('neg','mean'),n=('s','size')).reset_index();v=v[v.n>=5];v['age']=(D-pd.to_datetime(v.u)).dt.days;v['w']=.5**(v.age/120)*v.n/(v.n+5)
g=v.groupby('c');o=pd.DataFrame(dict(comments=g.n.sum(),videos=g.size(),raw=(v.s*v.w).groupby(v.c).sum()/g.w.sum(),negative=(v.neg*v.w).groupby(v.c).sum()/g.w.sum()))
b=c.groupby('c').s.var()/o.comments;k=(o.raw.var()-b.mean())/((o.raw.var()-b.mean())+b);niche=pd.read_csv(paths.config.CREATORS).set_index('creator_id').niche.reindex(o.index)
base=o.raw.groupby(niche).transform('median');o['mood']=base+k*(o.raw-base);o['mood_rank']=o.mood.groupby(niche).rank(pct=True)
lo=v.assign(x=v.s-v.c.map(niche).map(o.raw.groupby(niche).median())) ;o['bad_videos_share']=(lo.x<-.15).groupby(lo.c).mean()
o.loc[(o.comments<30)|(o.videos<3),['mood_rank','bad_videos_share']]=np.nan;o.round(4).to_csv(sys.argv[2],index_label='creator_id');print(sys.argv[1],len(o),o.describe().round(3).to_string())
