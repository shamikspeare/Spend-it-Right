"""Co-pilot planner: product + budget + the manager's filters -> who to book. Joins Influencer Intel, Trend Scout and the Campaign Auditor through joint.py. No language model.
from app.planner import Planner; Planner().plan('sunscreen','Skincare',1e6,ads=('segment',),goal='balanced')
Reads data/private, which holds creator codes and stored YouTube statistics."""
import json,pandas as pd
from app import config
from app.agents.campaign_auditor import label
from app.agents.trend_scout import live_scout
from . import joint
from .related_topics import A
ADS=('short_mention','segment','full_video','youtube_short');MS=json.load(open(config.PRICE_SETTINGS,encoding='utf-8'))
def check(budget,ads,goal,season):
    if not ads or set(ads)-set(ADS):raise ValueError('ads must be from '+', '.join(ADS))
    if goal not in joint.GOAL:raise ValueError('goal must be one of '+', '.join(joint.GOAL))
    if not budget>0:raise ValueError('budget must be above zero')
    if season and season not in MS['seasons']:raise ValueError('season must be one of '+', '.join(MS['seasons']))
class Planner:
    def __init__(s):
        rd=lambda f:pd.read_csv(f).set_index('creator_id')
        s.scout=live_scout.Scout();s.aud=label.table();s.c=rd(config.CREATORS);s.sh=rd(config.SHORTS_FORECAST);s.sr=rd(config.SHORTS_ENGAGEMENT).shorts_engagement_rate;m=rd(config.MOOD_YEAR);s.cold=set(m.index[m.cold]);s.st=pd.read_csv(config.SHORTS_TOPICS);s._runs={}
    def topic(s,product,category):
        """Trend Scout and Influencer Intel for one product and topic. The last 64 are kept, so changing a filter does not run the models again."""
        k=(product.lower(),category)
        if k not in s._runs:
            if len(s._runs)>=64:s._runs.pop(next(iter(s._runs)))
            s._runs[k]=s.scout.run(product,category,top=None)
        return s._runs[k]
    def candidates(s,product,category,ads=('segment',),related=True,sizes=(),niches=(),language=(),audience=(),avoid=(),season=None,extras=(),quotes=None,today=None):
        """Every creator, ad type and topic that passes the manager's filters, and the trend of each topic."""
        C=[];trend={};aud={}
        for j,t in enumerate([category]+(A[category] if related else [])):
            z=s.topic(product,t);trend[t]=z['trend'];L=z['table'].set_index('creator_id')
            for ad in ads:
                if ad=='youtube_short':  # own topics, own forecast, own price
                    q=s.st[s.st.topic==t].set_index('creator_id').shorts;f=s.sh.reindex(q.index);f=f[f.shorts_last_90_days>=1];rows=zip(f.index,f.shorts_views,f.low,f.high,f.recent_median10,q.reindex(f.index));rate=s.sr
                else:k=L.sponsored_views/L['views'];rows=zip(L.index,L.sponsored_views,L.low*k,L.high*k,L.usual_views,L.videos_in_category);rate=s.c.engagement_rate
                for i,v,lo,hi,usual,n in rows:
                    x=s.c.loc[i];p=x[f'sim_price_{ad}_usual'];real=(quotes or {}).get((i,ad))
                    if (sizes and x.tier not in sizes) or (niches and x.niche not in niches) or (pd.isna(p) and not real):continue
                    up=(MS['seasons'][season].get(x.niche,[0,0,0])[1] if season else 0)+sum(MS['extras'][e][1] for e in extras)
                    if i not in aud:aud[i]=label.audit(s.aud.loc[i] if i in s.aud.index else None,audience,avoid,language,today)
                    C.append(dict(id=i,format=ad,topic=t,main=j==0,trend=trend[t],views=float(v),low=float(lo),high=float(hi),price=int(real or round(p*(1+up))),rate=rate.get(i),cold=i in s.cold,audit=aud[i],usual_views=float(usual),videos_on_topic=int(n)))
        return C,trend
    def result(s,o,C,trend,product,category,budget,goal,ads,quotes=None):
        """Adds what the manager needs to see to a plan made by joint.py."""
        k={(c['id'],c['format'],c['topic']):c for c in C}
        for p in o['picks']:
            c=k[p['id'],p['format'],p['topic']];p.update(niche=s.c.niche[p['id']],size=s.c.tier[p['id']],subscribers=int(s.c.subscribers[p['id']]),low=c['low'],high=c['high'],ask=c['audit']['ask'],notes=c['audit']['notes'],price_is='real quote' if (p['id'],p['format']) in (quotes or {}) else 'simulated',price_low=None if pd.isna(s.c.loc[p['id'],f"sim_price_{p['format']}_low"]) else int(s.c.loc[p['id'],f"sim_price_{p['format']}_low"]),price_high=None if pd.isna(s.c.loc[p['id'],f"sim_price_{p['format']}_high"]) else int(s.c.loc[p['id'],f"sim_price_{p['format']}_high"]),usual_views=c['usual_views'],videos_on_topic=c['videos_on_topic'],trend=c['trend'],reasons=c['audit']['reasons'])
        return dict(product=product,category=category,trend=trend[category],related_topics={t:v for t,v in trend.items() if t!=category},goal=goal,ads=list(ads),budget=budget,candidates=len({c['id'] for c in C}),**o,note='Prices are simulated. low and high are for one post. Shorts views are the average of the next 5 Shorts and are less certain.')
    def plan(s,product,category,budget,ads=('segment',),goal='views',related=True,sizes=(),niches=(),language=(),audience=(),avoid=(),must=(),keep_out=(),season=None,extras=(),quotes=None,today=None):
        """Manager's filters. ads: any of ADS (short_mention = shout-out). goal: views, balanced or engagement. sizes: S+, S, A, B, C. related: allow topics Trend Scout suggests. quotes: {(creator, ad type): real price}."""
        check(budget,ads,goal,season)
        C,trend=s.candidates(product,category,ads,related,sizes,niches,language,audience,avoid,season,extras,quotes,today)
        return s.result(joint.plan(C,budget,goal,trend[category],related,must,keep_out),C,trend,product,category,budget,goal,ads,quotes)
if __name__=='__main__':
    P=Planner();pd.set_option('display.width',220)
    for a in(dict(product='sunscreen',category='Skincare',budget=1e6),dict(product='sunscreen',category='Skincare',budget=3e5,ads=('youtube_short',),goal='balanced'),dict(product='earbuds',category='Audio and wearables',budget=1e6,ads=('segment','youtube_short'),goal='engagement',sizes=('A','B','C'))):
        r=P.plan(**a,today='2026-12-28');print('\n##',a,r['trend'],r['related_topics'],'spent',r['spent'],'views',round(r['predicted_views']),'likes+comments',round(r['predicted_engagement']),'candidates',r['candidates']);print(pd.DataFrame(r['picks'])[['id','size','format','topic','posts','price','price_low','price_high','cost','pay_now','views','rate','label']].round(1).to_string(index=False));print(r['picks'][0]['why'])
