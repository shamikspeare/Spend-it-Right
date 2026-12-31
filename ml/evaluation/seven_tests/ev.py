import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.use('campaign_auditor')
paths.enter('planner_tests',__file__)
import sys;sys.path[:0]=[f"{paths.work('planner_tests')}jp",f"{paths.work('planner_tests')}ao"];import warnings;warnings.filterwarnings("ignore");import pickle,numpy as np,pandas as pd;from app.planner import joint;import settle;from app.planner.related_topics import A
WR={'short_mention':(.7,'long'),'segment':(1,'long'),'full_video':(2,'long'),'youtube_short':(1,'short')}
def nice(x):
    k=10**(int(np.floor(np.log10(x)))-1);return int(round(x/k)*k)
def cands(T,cat,formats,longt=None,related=True,known=True,shr=1.,med=None):
    """one row per creator x ad type x topic. known=True keeps only creators whose later results we can check."""
    C=[]
    for j,cn in enumerate([cat]+(A[cat] if related else [])):
        for f in formats:
            m,k=WR[f];t=(longt if (longt is not None and j==0) else T['long'][cn]) if k=='long' else T['short'][cn];pr=T['price_'+k];rl=T['rate_'+k];real=T['real_'+k]
            for i,v,n in zip(t.id,t.views,t.n):
                if i not in pr or pr[i] is None or i not in T['audit'] or (known and i not in real.index):continue
                C.append(dict(id=i,format=f,topic=cn,main=j==0,trend=T['trend'].get(cn,'unknown'),views=float(v),price=nice(pr[i]['usual']*m) if m!=1 else pr[i]['usual'],rate=rl.get(i),cold=i in T['cold'],audit=T['audit'][i],subs=T['subs'][i],n=n))
    return C
def famous(C,B,ms=.4):
    left=B;o=[];seen=set()
    for x in sorted([c for c in C if c['main']],key=lambda r:(-r['subs'],r['format'])):
        if x['id'] in seen or x['price']>left or x['price']>B*ms:continue
        n=int(min(2,left//x['price'],max(1,B*ms//x['price'])));left-=n*x['price'];seen.add(x['id']);o.append(dict(id=x['id'],format=x['format'],posts=n,cost=n*x['price'],label=x['audit']['label'],topic=x['topic'],suggested=False,views=x['views']*n,rate=x['rate']))
    return o
def old(C,B,goal,T,cat,eng):
    Q=[dict(id=c['id'],views=c['views'],low=0,high=0,price=c['price'],trend=T['trend'].get(cat,'unknown'),engagement_score=eng.get(c['id']),engagement_rate=c['rate'],audit=c['audit'],f=c['format']) for c in C if c['main']];f={c['id']:c for c in Q}
    r=settle.settle(Q,B,goal='engagement' if goal=='engagement' else 'views');return [dict(id=p['id'],format=f[p['id']]['f'],posts=p['posts'],cost=p['cost'],label=f[p['id']]['audit']['label'],topic=cat,suggested=False,views=p['views'],rate=f[p['id']]['engagement_rate']) for p in r['picks']]
def score(P,T):
    v=e=fl=0;tv=0
    for p in P:
        r=T['real_'+WR[p['format']][1]].loc[p['id']];v+=r.v*p['posts'];e+=r.e*p['posts'];fl+=p['cost'] if p['label']!='clear' else 0;tv+=r.v*p['posts']*joint.TRUST.get(p['label'],0)
    return dict(views=v,eng=e,flagged_rs=fl,trusted_views=tv,spent=sum(p['cost'] for p in P),creators=len(P),related_rs=sum(p['cost'] for p in P if p['suggested']))
