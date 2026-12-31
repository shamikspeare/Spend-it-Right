"""Writes engagement and Instagram tie-break columns into creators_india.csv and removes the hype columns. Safe to run again; touches only its own columns."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('campaign_auditor',__file__)
import pandas as pd,numpy as np,shutil,os
from engagement import *
OWN=['engagement_rate','engagement_normal_rate','engagement_score','engagement_trend','engagement_videos','comment_mood','creator_type','instagram_score']
HYPE=['hype_views_part','hype_engagement_part','hype_mood_part','hype_instagram_bonus','hype_score']
if __name__=='__main__':
    v=load();A=[]
    for T in [str(d.date()) for d in pd.date_range('2024-09-01','2026-06-01',freq='MS')]+['2026-10-12','2026-10-28']: F=feats(v,T);F['y']=target(v,T,F,30 if T>'2026-10-20' else 45);A.append(F)
    M=fit(pd.concat(A));F=feats(v,'2026-12-27');p=predict(M,F);normal,s=score(F,p);pct=lambda x:(100*np.exp(x+F.now)).round(2)
    o=pd.DataFrame(dict(engagement_rate=pct(p),engagement_normal_rate=pct(normal),engagement_score=s.round(),engagement_trend=np.where(F.n<15,'too few videos',np.where(F.trend>.2,'rising',np.where(F.trend<-.2,'falling','steady'))),engagement_videos=F.n))
    P=D+'creators_india.csv';b=paths.work('comments')+'creators_india_with_hype.csv'
    if not os.path.exists(b): shutil.copyfile(P,b)
    c=pd.read_csv(P,dtype=str,keep_default_na=False);keep=[x for x in c if x not in OWN+HYPE];n=pd.read_csv(P).set_index('creator_id')
    o=o.reindex(n.index[n.meets_minimum.eq('yes')]).reindex(n.index);o['comment_mood']=(pd.read_csv(f'{paths.AUDITOR}mood.csv').set_index('creator_id').mood.reindex(n.index).rank(pct=True)*100).round()
    r=n.instagram_to_youtube.where(n.instagram_match.eq('ok'));o['creator_type']=np.where(r.isna(),'unknown',np.where(r>1,'Instagram influencer','YouTuber'));o['instagram_score']=instagram_score(r)
    z=c[keep].join(o[OWN],on='creator_id');z.to_csv(f"{paths.work('tmp')}new_india.csv",index=False);q=pd.read_csv(f"{paths.work('tmp')}new_india.csv",dtype=str,keep_default_na=False);assert len(q)==len(c) and q[keep].equals(c[keep]);shutil.copyfile(f"{paths.work('tmp')}new_india.csv",P)
    print(o.describe().round(2).to_string());print(o.creator_type.value_counts().to_dict(),o.engagement_trend.value_counts().to_dict());g=o.join(n[['niche','tier']]);print(g.groupby('niche').engagement_rate.median(),g.groupby('tier')[['engagement_rate','engagement_score']].median());print(o.dropna().sample(6,random_state=1).to_string())
