"""Campaign Auditor: runs the detector on real creators, names the likely type and explains each alarm in plain words. Output: detector.csv"""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('campaign_auditor',__file__)
import pandas as pd,numpy as np,pickle
from detector import C,OUT
from train_detector import tab,lo,data,TYPE,cols
def explain(x,con,med):
    T=[];U=lambda c:x[c]>med[c]
    for c in con.sort_values(ascending=False).index:
        if con[c]<.15 or pd.isna(x[c]): continue
        if c.startswith('pv_') and c!='pv_iqr': t='Few real viewers (SponsorBlock users) for this many views' if not U(c) else None
        elif c.startswith('pl_') and c!='pl_iqr': t='Few real viewers (SponsorBlock users) for this many likes' if not U(c) else None
        elif c in('pv_iqr','pl_iqr'): t='Real viewers do not follow the views on some videos' if U(c) else None
        elif c in('like_vs_old','like_last_vs_old','like_late','like_break','like_break_z'): t='Likes per view are much '+('higher' if U(c) else 'lower')+' than on their older videos'
        elif c in('comment_break','comment_break_z','comment_vs_old','comment_last_vs_old'): t='Comments per view are much '+('higher' if U(c) else 'lower')+' than on their older videos'
        elif c=='like_vs_shorts': t='Likes per view are far '+('above' if U(c) else 'below')+' what their Shorts get'
        elif c in('subs_per_view','ls'): t='More subscribers than their lifetime views would normally bring' if U(c) else None
        elif c in('views_per_sub','like_per_sub','comment_per_sub'): t='Few views, likes or comments for this many subscribers' if not U(c) else None
        elif c in('like_lo','like_skew','like_slope','like_link','gap_slope','gap_link','like_iqr'): t='Likes do not keep up with views on some videos' if x.like_skew<med.like_skew or x.like_link<med.like_link else 'Some videos have far more likes than usual' if x.like_skew>med.like_skew+.3 else 'Likes per view jump around from video to video'
        elif c in('like_gap','like_hi','like_rate','like_rate_hi'): t=('Many' if U(c) else 'Few')+' likes for this many views'
        elif c.startswith('comment') or c=='like_minus_comment': t='Comments do not match the views or likes'
        elif c.startswith('views'): t='Views are far from their older or usual level'
        else: t=None
        if t and t not in T: T.append(t)
        if len(T)==2: break
    return T
def level(F,d): return np.where(F.p_n>=5,d['t1'][True],d['t1'][False])
def run(F,fold,hold,d,T):
    """Every creator is scored only by models and examples that never held them. Returns score, reasons' weights and type odds."""
    X=F[d['cols']];P=np.stack([m.predict(X,num_threads=4) for m in d['models']],1);Z=np.stack([m.predict(X,pred_contrib=True,num_threads=4)[:,:-1] for m in d['models']],2)
    k=fold.loc[F.creator_id].values;h=F.creator_id.isin(hold).values;p=np.where(h,P.mean(1),P[np.arange(len(F)),k]);z=np.where(h[:,None],Z.mean(2),Z[np.arange(len(F)),:,k])
    ft=fold.loc[T.creator_id].values;K=T.kind.map(TYPE).values;Q=[]
    for f in [None]+list(range(5)):
        m=h if f is None else (~h)&(k==f);t=np.ones(len(T),bool) if f is None else ft!=f
        if m.any(): Q.append(tab(T[t][d['cols']],K[t],X.iloc[np.flatnonzero(m)].set_axis(np.flatnonzero(m))))
    Q=pd.concat(Q).sort_index().set_axis(F.index);return (lo(p)+lo(1-Q.real.values))/2,pd.DataFrame(z,F.index,X.columns),Q
if __name__=='__main__':
    A,T,fold,hold=data();A=A[A.kind=='real'];d=pickle.load(open(C+'detector.pkl','rb'))
    p,z,Q=run(A,fold,hold,d,T);num=A[[c for c in d['cols'] if c!='niche']];med=num.median();al=np.where(p>=d['t2'],'strong',np.where(p>=level(A,d),'some',''))
    r=pd.DataFrame(dict(fake_score=(1/(1+np.exp(-p))).round(4),alarm=al,closest_to=np.where(al!='',Q.drop(columns='real').idxmax(axis=1),''),real_viewer_videos=A.p_n.astype(int),real_viewer_gap=A.pv_gap.round(2),n_likes=A.like_gap.notna(),n_comments=A.comment_gap.notna()),A.index)
    r['detector_reasons']=[' | '.join(explain(num.loc[i],z.loc[i].drop('niche'),med)) if r.alarm[i] else '' for i in r.index];r.to_csv(OUT+'detector.csv',index_label='creator_id');print(r.alarm.value_counts());print(r.closest_to.value_counts());print(r[r.alarm!=''].detector_reasons.value_counts().head(20).to_string())
    old=pd.read_csv(OUT+'number_checks.csv').set_index('creator_id').numbers;print(pd.crosstab(old,r.alarm))
