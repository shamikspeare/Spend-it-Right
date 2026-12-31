from lib import *
VP={**P,'num_leaves':31,'min_child_samples':200,'learning_rate':.06}
def vload(dr):
    E=load(dr).reset_index(drop=True);W=pd.read_pickle(dr+'/w.pkl');return E,W
def vfit(A,F,seed=0):return lgb.train({**VP,'objective':'l1','seed':seed},lgb.Dataset(A[F],A.y-A.b,free_raw_data=True),220),lgb.train({**VP,'objective':'l2','seed':seed},lgb.Dataset(A[F],(A.y-A.b).clip(-3,3)),200)
def vpred(ms,B,F):return np.mean([m.predict(B[F],num_threads=NT) for m in ms],0)+B.b.values
SF=OLD+KF+NEW
def video_stage(E,W,D,folds=4,cap=150000):
    """video-level predictions for training rows (creator never seen by the model that predicts it) and for rows on date D"""
    VF=['j']+[c for c in W if c.startswith('v_')]+[c for c in W if c[0]=='z'];F=SF+VF
    m=(W.tt.values<=D-30);Wt=W[m];Ws=W[E.D.values[W.row]==D]
    mk=lambda w:pd.concat([w.reset_index(drop=True),E.loc[w.row,SF+['creator_id']].reset_index(drop=True)],axis=1)
    A,B=mk(Wt),mk(Ws);cc=A.creator_id.astype('category').cat.codes.values;f=(cc*7919)%folds;rs=np.random.default_rng(0);A['q']=np.nan
    for i in range(folds):
        t=np.where((f!=i)&(A.j.values<8))[0];t=rs.choice(t,min(len(t),cap),replace=False);A.loc[f==i,'q']=vpred(vfit(A.iloc[t],F,i),A[f==i],F)
    t=np.where(A.j.values<8)[0];t=rs.choice(t,min(len(t),cap),replace=False);ms=vfit(A.iloc[t],F,9);B['q']=vpred(ms,B,F);return A,B,ms,F
def agg(E,Q,N):
    Q=Q[Q.j<N];g=Q.groupby('row').q;o=pd.DataFrame({f'g_mean':g.mean(),f'g_max':g.max()});o['g_lme']=np.log(np.exp(Q.q).groupby(Q.row).mean());o['g_n']=g.size();o=o[o.g_n==N];return o
GF=['g_mean_r','g_max_r','g_lme_r']
def add(X,a):
    X=X.join(a,how='left')
    for c in('g_mean','g_max','g_lme'):X[c+'_r']=X[c]-X.b
    return X
