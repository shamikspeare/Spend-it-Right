"""Trains the detector on 75% of creators and sets the two alarm levels. The other 25% are kept for the one final test."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
import pandas as pd,numpy as np,lightgbm as lgb,pickle
from detector import C,OUT,cols,PAR
A=pd.read_pickle(C+'det_train.pkl');M,fold,hold=pickle.load(open(C+'det_models.pkl','rb'));old=pd.read_csv(OUT+'number_checks.csv').set_index('creator_id').numbers
real=A[A.kind=='real'];ok=real.creator_id.map(old).isin(['looks normal','cannot check'])
neg=real[ok&~real.creator_id.isin(hold)];pos=A[A.kind!='real'];T=pd.concat([neg,pos]);X=T[cols(T)];w=np.where(T.y==0,len(pos)/len(neg),1.);f=fold.loc[T.creator_id].values
o=np.zeros(len(T));B=[]
for k in range(5):
    t=f!=k;m=lgb.train(PAR,lgb.Dataset(X[t],T.y[t],weight=w[t]),400);B.append(m);o[~t]=m.predict(X[~t],num_threads=4)
n=np.sort(o[T.y.values==0]);t1,t2=np.quantile(n,.98),np.quantile(n,.995);print('alarm levels',round(t1,3),round(t2,3))
T['p']=o;print('caught in training folds at 2% false alarms');print(T[T.y==1].groupby('kind').p.agg(lambda x:(x>t1).mean()).round(2).to_string())
g=pd.Series(sum(b.feature_importance('gain') for b in B),X.columns).sort_values(ascending=False);print((g/g.sum()).head(16).round(3).to_string())
pickle.dump(dict(models=B,t1=t1,t2=t2,cols=list(X.columns)),open(C+'detector.pkl','wb'))
