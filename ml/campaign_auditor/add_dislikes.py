"""Campaign Auditor: dislikes. YouTube hides them, so they come from Return YouTube Dislike (returnyoutubedislike.com): its public estimate, and the raw votes of its add-on users.
Dislike share = dislikes / (likes + dislikes).
1 A video is DISQUALIFIED when the service's estimated share is over 30% (more dislikes than likes is over 50%, so it is covered). label.py then gives 'check first' for one such video and 'hold' for two.
2 A video is FLAGGED when add-on users alone are clearly over 30% (90% sure). Add-on users dislike more than ordinary viewers, so this is a note, not a disqualification.
3 The engagement score falls with the creator's share among add-on users: no cut at the niche's normal share or below, down to zero at 30%. Few votes pull a creator to the niche's normal share.
4 The engagement rate loses the estimated dislikes for each 100 views.
Writes dislikes.csv and the engagement columns of creators_india.csv. Safe to run again; run after add_engagement.py."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('campaign_auditor',__file__)
import pandas as pd,numpy as np,sys,os,shutil
from scipy.stats import beta
D=f'{paths.CREATOR_LISTS}';P=D+'creators_india.csv';LIMIT=.30;K=30  # K: votes at which a creator's own share and the niche's count equally
R=paths.work('campaign_auditor');OUT=f'{paths.AUDITOR}dislikes.csv'
NEW=['engagement_score_before_dislikes','engagement_rate_before_dislikes','dislike_share','dislike_normal_share','dislike_votes','videos_disqualified','videos_dislike_flagged']
def votes():
    r=pd.concat([pd.read_csv(R+f) for f in('real_likes.csv',) if os.path.exists(R+f)]).drop_duplicates('video_id').dropna(subset=['raw_likes']);n=r.raw_likes+r.raw_dislikes
    r['est_share']=r.dislikes/(r.dislikes+r.ryd_likes);r['sure_low']=beta.ppf(.1,r.raw_dislikes+.5,r.raw_likes+.5)
    r['disqualified']=r.est_share>LIMIT;r['flagged']=(r.sure_low>LIMIT)&(n>=10)&~r.disqualified;return r
def table(c):
    r=votes();v=pd.read_csv(paths.RAW+'indian_videos_5y.csv',usecols=['video_id','creator_id']);r=r.merge(v,on='video_id');g=r.groupby('creator_id')
    t=pd.DataFrame(dict(up=g.raw_likes.sum(),down=g.raw_dislikes.sum(),videos_disqualified=g.disqualified.sum(),videos_dislike_flagged=g.flagged.sum(),dislike_videos=g.size(),est=g.est_share.median())).join(c.niche)
    m=t.groupby('niche')[['up','down']].apply(lambda x:((x.down)/(x.up+x.down)).where(x.up+x.down>=20).median());t['dislike_normal_share']=t.niche.map(m)
    t['dislike_votes']=(t.up+t.down).astype(int);t['dislike_share']=(t.down+K*t.dislike_normal_share)/(t.dislike_votes+K)
    t['factor']=(1-(t.dislike_share-t.dislike_normal_share)/(LIMIT-t.dislike_normal_share)).clip(0,1)
    for k in('disqualified','flagged'): t[k+'_ids']=r[r[k]].groupby('creator_id').video_id.agg(' '.join)
    return t,r
if __name__=='__main__':
    c=pd.read_csv(P,dtype=str,keep_default_na=False);n=pd.read_csv(P).set_index('creator_id');t,r=table(n);t=t.reindex(n.index)
    s0=n.get('engagement_score_before_dislikes',n.engagement_score);r0=n.get('engagement_rate_before_dislikes',n.engagement_rate);f=t.factor.fillna(1)
    o=pd.DataFrame(index=n.index);o['engagement_score_before_dislikes']=s0;o['engagement_rate_before_dislikes']=r0
    e=(t.dislike_share/t.dislike_normal_share*.02).clip(0,.5).fillna(.02)  # the service puts a usual video near 2% dislikes
    o['engagement_score']=(s0*f).round();o['engagement_rate']=(r0*(1-e/(1-e))).round(2)
    o['dislike_share']=(100*t.dislike_share).round(1);o['dislike_normal_share']=(100*t.dislike_normal_share).round(1)
    for k in('dislike_votes','videos_disqualified','videos_dislike_flagged'): o[k]=t[k].astype('Int64')
    keep=[x for x in c if x not in o.columns];cols=[x for x in c if x not in NEW]+NEW
    z=c[keep].join(o,on='creator_id')[cols];z.to_csv(f"{paths.work('tmp')}new_india.csv",index=False);q=pd.read_csv(f"{paths.work('tmp')}new_india.csv",dtype=str,keep_default_na=False);assert len(q)==len(c) and q[keep].equals(c[keep])
    b=paths.work('comments')+'creators_india_before_dislikes.csv'
    if not os.path.exists(b): shutil.copyfile(P,b)
    shutil.copyfile(f"{paths.work('tmp')}new_india.csv",P)
    t.join(o[['engagement_score_before_dislikes','engagement_score']]).drop(columns=['niche']).dropna(subset=['dislike_votes']).round(3).to_csv(OUT,index_label='creator_id')
    d=s0-o.engagement_score;print('creators with votes',(t.dislike_votes>0).sum(),'20+',(t.dislike_votes>=20).sum(),'normal share',t.groupby('niche').dislike_normal_share.first().round(3).to_dict())
    print('score cut 5+',(d>=5).sum(),'20+',(d>=20).sum(),'videos disqualified',int(r.disqualified.sum()),'flagged',int(r.flagged.sum()),'read',len(r));print(t[(d>=20)|(t.videos_disqualified>0)].assign(cut=d)[['up','down','dislike_share','videos_disqualified','videos_dislike_flagged','cut']].sort_values('cut').tail(25).round(2).to_string())
