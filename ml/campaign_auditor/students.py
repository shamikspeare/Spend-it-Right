"""Campaign Auditor, part 5: comment mood for all comments. A small model learns from
(1) Yama's labels on 5,000 of our comments, (2) 3,190 Hinglish YouTube comments labelled by people (shae2977/hinglish-youtube-sentiments-dataset, CC BY 4.0),
(3) Tamil YouTube comments labelled by people for insults (DravidianCodeMix, CC BY 4.0). Text is read as letter pieces plus potion-multilingual-128M meaning vectors (MIT). Output: mood.csv"""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('campaign_auditor',__file__)
import json,gzip,numpy as np,pandas as pd,sys,os,warnings;warnings.filterwarnings('ignore')
os.environ.setdefault('HF_HUB_DISABLE_XET','1')
from model2vec import StaticModel
from sklearn.feature_extraction.text import HashingVectorizer,TfidfTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from scipy.sparse import hstack,vstack,csr_matrix
from joblib import Parallel,delayed
D=f'{paths.CREATOR_LISTS}';C=paths.work('campaign_auditor');E=os.environ.get('EXT',f"{paths.work('external')}");OUT=f'{paths.AUDITOR}'
pm=StaticModel.from_pretrained('minishlab/potion-multilingual-128M');hv=HashingVectorizer(analyzer='char_wb',ngram_range=(1,4),n_features=2**18,norm=None,alternate_sign=False);tf=TfidfTransformer(sublinear_tf=True)
def mat(t,fit=False):
    h=hv.transform(t);h=tf.fit_transform(h) if fit else tf.transform(h);e=pm.encode(list(t));e=e/np.maximum(np.linalg.norm(e,axis=1,keepdims=True),1e-6);return hstack([h,csr_matrix(e*1.5)]).tocsr()
def fit(X,P,w):
    n,k=P.shape;W=(P*w[:,None]).T.ravel();j=W>.03;return LogisticRegression(C=3,max_iter=120,tol=1e-3).fit(vstack([X]*k)[j],np.repeat(np.arange(k),n)[j],sample_weight=W[j])
if __name__=='__main__':
    com=[(d['v'],i,d['c'],d['p'],k[4][:300]) for d in map(json.loads,gzip.open(paths.work('comments')+'comments_2026-12-28.jsonl.gz','rt')) for i,k in enumerate(d['k']) if len(k[4].strip())>1]
    A=pd.DataFrame(com,columns=['v','i','c','p','t']);A['key']=A.v+':'+A.i.astype(str)
    L=pd.DataFrame({y[1]:y[2] for y in map(json.loads,open(C+'yama_labels.jsonl')) if y[0]=='mood'}).T
    Y=pd.DataFrame(dict(pos=L.positive,neu=L.neutral+L.spam,neg=L.criticism+L.hate));Y=Y.div(Y.sum(1),axis=0);S=A.set_index('key').loc[Y.index]
    h=pd.read_csv(E+'hing.csv').dropna(subset=['comment','sentiment']).drop_duplicates('comment');H=pd.get_dummies(h.sentiment)[['Positive','Neutral','Negative']].astype(float).values
    d=pd.concat([pd.read_parquet(E+f'dr_{s}.parquet') for s in('train','dev','test')]).drop_duplicates('text');d=pd.concat([d[d.label==0].sample(3000,random_state=0),d[d.label.isin([2,3,4,5])].sample(3000,random_state=0)]);T=np.where((d.label==0).values[:,None],[[.45,.5,.05]],[[0,.1,.9]])
    text=pd.concat([S.t,h.comment.str.slice(0,300),d.text.str.slice(0,300)]);P=np.vstack([Y.values,H,T]);grp=np.r_[S.c.values,h.video_id.values,[f'd{i}' for i in range(len(d))]];src=np.r_[[0]*len(S),[1]*len(h),[2]*len(d)]
    # people chose many negative comments for their sets, so classes are weighed back to the mix seen in our own comments
    pri=np.array([.42,.46,.12]);w=np.ones(len(P))
    for s,z in((1,1.),(2,.3)): m=src==s;w[m]=z*(P[m]*(pri/P[m].mean(0))).sum(1)
    X=mat(text,True);o=np.zeros_like(P);o1=np.zeros_like(P)
    def one(a,b): return b,fit(X[a],P[a],w[a]).predict_proba(X[b]),(lambda k:fit(X[k],P[k],w[k]).predict_proba(X[b]))(a[src[a]==0])
    for b,p,p1 in Parallel(3)(delayed(one)(a,b) for a,b in GroupKFold(3).split(X,groups=grp)): o[b],o1[b]=p,p1
    m=src==1;y=P.argmax(1);bal=lambda q:q/pri  # judged on an even mix
    print('people labels, Hinglish: Yama-only student',(bal(o1)[m].argmax(1)==y[m]).mean().round(3),'with people labels',(bal(o)[m].argmax(1)==y[m]).mean().round(3));m=src==0;print('agrees with Yama on ours',(o[m].argmax(1)==y[m]).mean().round(3))
    from sklearn.metrics import roc_auc_score as auc
    for s,n in((1,'Hinglish negative'),(2,'Tamil insults')): m=src==s;print(n,'auc before',round(auc(P[m][:,2]>.5,o1[m][:,2]),3),'after',round(auc(P[m][:,2]>.5,o[m][:,2]),3))
    M=fit(X,P,w);q=np.vstack([M.predict_proba(mat(A.t.iloc[i:i+60000])) for i in range(0,len(A),60000)])
    A['pos'],A['neg']=q[:,0],q[:,2];A['s']=A.pos-1.25*A.neg
    g=A.groupby('c');n=g.size();r=pd.DataFrame(dict(mood_comments=n,positive=g.pos.mean(),negative=g.neg.mean(),raw=g.s.mean()));sv=g.s.var()/n;b=max(r.raw.var()-sv.mean(),1e-4);k=b/(b+sv.fillna(1));r['mood']=r.raw.mean()+k*(r.raw-r.raw.mean());r['negative_low']=r.negative-1.96*g.neg.std()/np.sqrt(n)
    a,z=A[A.p].groupby('c'),A[~A.p].groupby('c');ok=(a.size()>=40)&(z.size().reindex(a.size().index)>=40);r['ad_mood_change']=(a.s.mean()-z.s.mean()).where(ok)
    old=pd.read_csv(OUT+'mood.csv').set_index('creator_id');print('link with first version',r.mood.corr(old.mood.reindex(r.index),method='spearman').round(2));r.drop(columns='raw').round(4).to_csv(OUT+'mood.csv',index_label='creator_id');print(r.describe().round(3).to_string())
