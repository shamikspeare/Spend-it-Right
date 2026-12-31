import os,numpy as np,pandas as pd,lightgbm as lgb,warnings;warnings.filterwarnings('ignore')
from sklearn.linear_model import Ridge;from sklearn.ensemble import ExtraTreesRegressor;from sklearn.neural_network import MLPRegressor
CATS=['niche','category','language'];NT=int(os.environ.get('NT','4'))
def load(dr):
    E=pd.read_pickle(dr+'/e.pkl')
    for c in CATS:E[c]=E[c].astype('category')
    E['b']=(E.med10+E.med30+E.avg10+E.avg30)/4;E['b_eng']=E.eng_avg10
    for c in('med3','med5','med10','med15','med30','med100','avg3','avg5','avg10','avg15','avg30','avg100','last','max30','q0','q1','q2','yr1','yr2','yr3','peak','low','kf'):E['r_'+c]=E[c]-E.b
    return E
OLD=['r_'+c for c in('med5','med10','med30','med100','avg5','avg10','avg30','avg100','last','max30','q1','q2','yr1','yr2','yr3','peak','low')]+['b','slope','since_peak','sd10','sd30','hit','flop','up30','up90','up365','since_upload','maxgap','dur30','dur_shift','dur_sd','paid30','u_topic_now','u_topic_long','u_topic_n']+CATS
KF=['r_kf','kf_dir','kf_sd','kf_noise'];NEW=['r_med3','r_avg3','r_med15','r_avg15','r_q0','niche_mom'];ENG=['er10','er30','cr10','cr30','eng_avg10']
PLN=['dur','durmin','durlift','toplift','topmax','topfit','topic_now','topic_long']
def feats(N,kf=True):return OLD+[f'N{N}_{p}' for p in PLN]+(KF+NEW if kf else [])
def split(E,N,D,y='y'):
    c=f'N{N}_{y}';X=E[E[c].notna()]
    if y=='eng':X=X[X.b_eng.notna()&X.er30.notna()]
    return X[X[f'N{N}_last']<=D-30],X[X.D==D]
P=dict(learning_rate=.03,num_leaves=15,min_child_samples=60,feature_fraction=.5,bagging_fraction=.7,bagging_freq=1,lambda_l2=10,verbose=-1,num_threads=NT)
def lg(tr,te,F,y,b,obj='l1',seed=0,n=350,**k):
    m=lgb.train({**P,'objective':obj,'seed':seed,**k},lgb.Dataset(tr[F],tr[y]-tr[b]),n);return te[b].values+m.predict(te[F]),m
def num(tr,te,F):
    f=[c for c in F if c not in CATS];md=tr[f].median();lo,hi=tr[f].quantile(.005),tr[f].quantile(.995);out=[]
    for q in(tr,te):
        a=q[f].fillna(md).clip(lo,hi,axis=1).fillna(0);out.append(a)
    mu,sd=out[0].mean(),out[0].std()+1e-9;dm=[pd.get_dummies(q.niche).astype(float).values for q in(tr,te)];return [np.hstack([((o-mu)/sd).values,g]).astype('float32') for o,g in zip(out,dm)]
def others(tr,te,F,y,b,which=('ridge','et','mlp'),seed=0):
    A,B=num(tr,te,F);t=(tr[y]-tr[b]).clip(-2.5,2.5).values;o={}
    if 'ridge' in which:o['ridge']=te[b].values+Ridge(300).fit(A,t).predict(B)
    if 'et' in which:o['et']=te[b].values+ExtraTreesRegressor(150,min_samples_leaf=8,max_features=.35,bootstrap=True,max_samples=.5,n_jobs=NT,random_state=seed).fit(A,t).predict(B)
    if 'mlp' in which:o['mlp']=te[b].values+np.mean([MLPRegressor(hidden_layer_sizes=(48,),alpha=3,batch_size=512,learning_rate_init=1e-3,max_iter=12,random_state=s).fit(A,t).predict(B) for s in(0,1)],0)
    return o
