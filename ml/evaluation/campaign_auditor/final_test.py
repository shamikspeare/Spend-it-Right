"""The one final test of version 3. Creators the detector never saw; 13 kinds of planted fakes with new random numbers, 6 kinds never used in training.
Alarm levels were fixed before this ran. Version 2 is scored on exactly the same planted creators."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.use('campaign_auditor')
paths.enter('campaign_auditor',__file__)
import pandas as pd,numpy as np,pickle
from detector import *
from train_detector import data,TYPE
from judge import run,level
A,T,fold,hold=data();v,_,_=base();M=pickle.load(open(C+'det_models.pkl','rb'))[0];d=pickle.load(open(C+'detector.pkl','rb'));d2=pickle.load(open(C+'detector_v2.pkl','rb'));R=np.random.default_rng(777)
H=v[v.creator_id.isin(hold)];old=pd.read_csv(OUT+'number_checks.csv').set_index('creator_id').numbers;use=set(old.index[old=='looks normal'])&hold
L=[feats(gaps(H,M,fold)).assign(kind='untouched, all'),]
for k in SEEN[:-1]+UNSEEN: L.append(feats(gaps(plant(H[H.creator_id.isin(use)],k,R),M,fold)).assign(kind=k))
F=pd.concat(L);F['cid']=F.creator_id;F=F.set_axis(np.arange(len(F)));s,_,Q=run(F,fold,hold,d,T)
s2=np.mean([m.predict(F[d2['cols']]) for m in d2['models']],0)
F['v3']=s>=level(F,d);F['v2']=s2>=d2['t1'];F['strong']=s>=d['t2'];F['says']=Q.drop(columns='real').idxmax(axis=1);F['panel']=F.p_n>=5;F.to_pickle(C+'final_test.pkl')
g=F.groupby('kind',sort=False);t=pd.DataFrame(dict(creators=g.size(),version_2=g.v2.mean(),version_3=g.v3.mean(),strong=g.strong.mean(),with_real_viewers=F[F.panel].groupby('kind').v3.mean(),v2_same_creators=F[F.panel].groupby('kind').v2.mean(),without=F[~F.panel].groupby('kind').v3.mean())).round(3);t['used_in_training']=t.index.isin(SEEN)
t.to_csv('final_test.csv');print(t.to_string());print('creators with real-viewer counts',F[F.kind=='untouched, all'].panel.sum());print(pd.crosstab(F.kind[F.v3],F.says[F.v3]))
