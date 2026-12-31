"""Campaign Auditor, part 2: turn the raw measures into flags and 0-100 scores. Output: number_checks.csv"""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('campaign_auditor',__file__)
import pandas as pd,numpy as np
from checks import shrink,peer,pct,OUT
from pyod.models.iforest import IForest
from pyod.models.lof import LOF
from pyod.models.ecod import ECOD
from scipy.stats import norm
REASON=dict(low_likes='Few likes for this many views',low_comments='Few comments for this many views',likes_not_comments='Likes look high next to the comments',
 too_even='Likes per view are almost the same on every video',weak_link='Likes do not rise when views rise',empty_spikes='Some videos jump in views without matching likes',
 sudden_shift='Likes per view dropped suddenly and stayed low',quiet_subs='Few views for this many subscribers')
FLAG=2.5
def score(d):
    d=d.copy()
    lg=pd.Series(shrink(d.like_gap,d.like_var,d.n_l),d.index);cg=pd.Series(shrink(d.comment_gap,d.comment_var,d.n_c),d.index)
    Z=pd.DataFrame(dict(low_likes=-peer(d,lg),low_comments=-peer(d,cg),likes_not_comments=peer(d,lg-cg),too_even=-peer(d,np.log(d.like_var.clip(lower=.03))),
      weak_link=-peer(d,np.arctanh(d.view_like_link.clip(-.99,.995))),empty_spikes=d.empty_spikes/.05,sudden_shift=-d['shift']/2.5,quiet_subs=-peer(d,np.log(d.views_per_sub))))
    Z.loc[Z.low_likes>FLAG,'likes_not_comments']=0  # same sign, do not count twice
    can=Z.low_likes.notna()&Z.low_comments.notna()
    F=(Z>FLAG)
    # three anomaly models vote; only the suspicious direction counts, so unusually good creators are not flagged
    A=Z[can].fillna(0).clip(0,8);S=[]
    for m in(IForest(n_estimators=300,random_state=0),LOF(n_neighbors=35),ECOD()):
        s=m.fit(A.values).decision_scores_;S.append(pd.Series(s,A.index).rank(pct=True))
    a=norm.ppf(pd.concat(S,axis=1).clip(.0005,.9995)).mean(axis=1);d['anomaly']=pd.Series(a,A.index)
    # false-alarm control: learn "normal" from the middle of the total suspicion, then Benjamini-Hochberg at 10%
    t=np.sqrt((A**2).sum(axis=1));q=t.quantile([.1,.25,.5,.65]);sl,ic=np.polyfit(norm.ppf([.1,.25,.5,.65]),q,1);p=pd.Series(norm.sf((t-ic)/sl),A.index).sort_values()
    bh=(p*len(p)/np.arange(1,len(p)+1))[::-1].cummin()[::-1];d['false_alarm_rate']=bh
    d['n_flags']=F.sum(axis=1);fam=F[['low_likes','low_comments','likes_not_comments']].any(axis=1).astype(int)+F.drop(columns=['low_likes','low_comments','likes_not_comments']).sum(axis=1);d['odd']=(d.false_alarm_rate<.1)&(d.anomaly.rank(pct=True)>.9)  # likes and comments count as one sign
    d['numbers']=np.where(~can,'cannot check',np.where(d.odd&((fam>=2)|(F.low_likes&F.low_comments)),'several odd signs',np.where((d.odd&(d.n_flags>=1))|(d.n_flags>=3),'something to check','looks normal')))
    d['reasons']=[' | '.join(REASON[k] for k in Z.columns[(Z.loc[i]>FLAG).values][np.argsort(-Z.loc[i][Z.loc[i]>FLAG].values)]) for i in d.index]
    ok=d.returning_share.notna();y=np.log(d.returning_share[ok]+.01);X=np.c_[np.ones(ok.sum()),np.log(d.commenters[ok]),np.log(d.commenters[ok])**2]
    r=pd.Series(y-X@np.linalg.lstsq(X,y,rcond=None)[0],y.index).reindex(d.index)
    L=pd.DataFrame(dict(returning=peer(d,r)));d['loyalty']=pct(L.returning)  # likes and comments are in the hype score, so loyalty is returning commenters only
    d['steadiness']=pct(-(peer(d,np.log(d.swing))+peer(d,d.weak_share)+peer(d,np.log(d.top_share))))
    return d,Z,L
if __name__=='__main__':
    d,Z,L=score(pd.read_pickle(f"{paths.work('campaign_auditor')}d.pkl"))
    print(d.numbers.value_counts(),(d.false_alarm_rate<.1).sum(),(Z>FLAG).sum(),d.n_flags.value_counts(),sep='\n')
    
    k=['niche','tier','usual_views','views_per_sub','like_gap','comment_gap','n_flags','false_alarm_rate','reasons'];pd.set_option('display.width',300,'display.max_colwidth',190)
    print(d[d.numbers=='several odd signs'].sort_values('false_alarm_rate')[k].round(2).to_string())
    d['shift_date']=d.shift_date.where(Z.sudden_shift>FLAG)
    d.reset_index()[['creator_id','niche','tier','numbers','n_flags','reasons','shift_date','loyalty','steadiness','returning_share','usual_views','views_per_sub','like_gap','comment_gap','n']].round(3).to_csv(OUT+'number_checks.csv',index=False)
