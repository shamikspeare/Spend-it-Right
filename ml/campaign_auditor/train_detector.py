"""Trains the detector on 75% of creators and sets the two alarm levels. The other 25% are kept for the one final test.
Two models vote with equal weight: our LightGBM, and TabICL v2 (soda-inria, BSD-3), a ready-made table model that needs no training of its own. TabICL also names the type of fake."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('campaign_auditor',__file__)
import pandas as pd,numpy as np,lightgbm as lgb,pickle,sys
from detector import C,OUT,cols,PAR
TYPE=lambda k:'real' if k=='real' else 'views and likes' if k.startswith('package') else 'views' if k.startswith('views') else 'likes' if k.startswith('likes') else 'subscribers'
def lo(p): p=np.clip(p,1e-5,1-1e-5);return np.log(p/(1-p))
def tab(Xa,ya,Xb,n=2):
    """TabICL, sees real creators and planted fakes as examples and answers for new rows. Columns order: classes sorted."""
    from tabicl import TabICLClassifier
    m=TabICLClassifier(n_estimators=n,random_state=0,batch_size=2);f=lambda X:X.assign(niche=X.niche.astype(str));m.fit(f(Xa),ya)
    return pd.DataFrame(np.vstack([m.predict_proba(f(Xb.iloc[i:i+1500])) for i in range(0,len(Xb),1500)]),Xb.index,m.classes_)
def data():
    A=pd.read_pickle(C+'det_train.pkl');M,fold,hold=pickle.load(open(C+'det_models.pkl','rb'));old=pd.read_csv(OUT+'number_checks.csv').set_index('creator_id').numbers
    real=A[A.kind=='real'];ok=real.creator_id.map(old).isin(['looks normal','cannot check'])
    T=pd.concat([real[ok&~real.creator_id.isin(hold)],A[A.kind!='real']]);return A,T,fold,hold
if __name__=='__main__':
    A,T,fold,hold=data();X=T[cols(T)];y=T.y.values;w=np.where(y==0,(y==1).sum()/(y==0).sum(),1.);f=fold.loc[T.creator_id].values;K=T.kind.map(TYPE).values
    o=np.zeros(len(T));q=[None]*5;B=[]
    k=int(sys.argv[1]) if len(sys.argv)>1 else None
    if k is not None:  # one fold of TabICL, so the five can run apart
        t=f!=k;r=np.random.default_rng(k);z=np.flatnonzero(t);tab(X.iloc[z],K[z],X[~t]).assign(i=np.flatnonzero(~t)).to_pickle(C+f'tab{k}.pkl');sys.exit()
    for k in range(5):
        t=f!=k;m=lgb.train(PAR,lgb.Dataset(X[t],y[t],weight=w[t]),400);B.append(m);o[~t]=m.predict(X[~t],num_threads=4)
    Q=pd.concat([pd.read_pickle(C+f'tab{k}.pkl') for k in range(5)]).set_index('i').sort_index();pt=1-Q.real.values
    S={'LightGBM':lo(o),'TabICL':lo(pt),'both':(lo(o)+lo(pt))/2};R={}
    for n,s in S.items(): R[n]=pd.Series(s>np.quantile(s[y==0],.98)).groupby(T.kind.values).mean()
    print('caught in training folds at 2% false alarms');print(pd.DataFrame(R).round(2).to_string())
    s=S['both'];has=(T.p_n>=5).values;t2=np.quantile(s[y==0],.995)
    # 2% false alarms inside each group (with and without real-viewer counts), because the outside count makes honest creators easier to clear
    cut=lambda a:np.sort(a)[int(np.ceil((len(a)+1)*.98))-1];t1={h:cut(s[(y==0)&(has==h)]) for h in(True,False)};print('alarm levels',t1,t2,'honest creators',{h:int(((y==0)&(has==h)).sum()) for h in t1});L=np.where(has,t1[True],t1[False]);print('both, two levels',pd.Series(s>L).groupby(T.kind.values).mean().round(2).to_dict())
    print('with real-viewer counts',pd.Series(s>L)[has].groupby(T.kind.values[has]).mean().round(2).to_dict());print('without',pd.Series(s>L)[~has].groupby(T.kind.values[~has]).mean().round(2).to_dict())
    g=pd.Series(sum(b.feature_importance('gain') for b in B),X.columns).sort_values(ascending=False);print((g/g.sum()).head(20).round(3).to_dict())
    pickle.dump(dict(models=B,t1=t1,t2=t2,cols=list(X.columns)),open(C+'detector.pkl','wb'))
