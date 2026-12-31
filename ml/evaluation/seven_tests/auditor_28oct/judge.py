"""Campaign Auditor: runs the detector on real creators and explains each alarm in plain words. Output: detector.csv"""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
import pandas as pd,numpy as np,pickle
from detector import C,OUT
def explain(x,con,med):
    T=[];U=lambda c:x[c]>med[c]
    for c in con.sort_values(ascending=False).index:
        if con[c]<.15 or pd.isna(x[c]): continue
        if c in('like_vs_old','like_last_vs_old','like_late'): t='Likes per view are much '+('higher' if U(c) else 'lower')+' than on their older videos'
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
def run(F,fold,hold,d):
    X=F[d['cols']];P=np.stack([m.predict(X,num_threads=4) for m in d['models']],1);Z=np.stack([m.predict(X,pred_contrib=True,num_threads=4)[:,:-1] for m in d['models']],2)
    k=fold.loc[F.creator_id].values;h=F.creator_id.isin(hold).values;p=np.where(h,P.mean(1),P[np.arange(len(F)),k]);z=np.where(h[:,None],Z.mean(2),Z[np.arange(len(F)),:,k]);return p,pd.DataFrame(z,F.index,X.columns)
if __name__=='__main__':
    A=pd.read_pickle(C+'det_train.pkl');A=A[A.kind=='real'];M,fold,hold=pickle.load(open(C+'det_models.pkl','rb'));d=pickle.load(open(C+'detector.pkl','rb'))
    p,z=run(A,fold,hold,d);num=A[[c for c in d['cols'] if c!='niche']];med=num.median();r=pd.DataFrame(dict(fake_score=p.round(4),alarm=np.where(p>=d['t2'],'strong',np.where(p>=d['t1'],'some','')),n_likes=A.like_gap.notna(),n_comments=A.comment_gap.notna()),A.index)
    r['detector_reasons']=[' | '.join(explain(num.loc[i],z.loc[i].drop('niche'),med)) if r.alarm[i] else '' for i in r.index];r.to_csv(OUT+'detector.csv',index_label='creator_id');print(r.alarm.value_counts());print(r[r.alarm!=''].detector_reasons.value_counts().head(12))
    old=pd.read_csv(OUT+'number_checks.csv').set_index('creator_id').numbers;print(pd.crosstab(old,r.alarm))
