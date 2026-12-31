"""The joint layer: one number per possible booking, made from all three models, then the budget is spent on the best numbers.

worth = predicted views (Influencer Intel) x trust x mood (Campaign Auditor) x topic (Trend Scout) x goal
  trust   clear 1, check first .7, hold = not booked
  mood    .9 only if the audience was clearly colder than the niche on most videos of the past year, else 1
  topic   1 for the product's own topic; .9 or .8 for a related topic that is growing or steady; fading related topics are not used
  goal    views: 1. engagement: the creator's expected like+comment rate / usual rate. balanced: square root of that
Trend Scout also sets how much of the budget may go to related topics: 10% if the product's own topic grows, 25% if steady, 40% if fading.
Nothing here is trained; settings were checked on 28 Sep 2026 data only (see README). Real views are always shown without these factors."""
import numpy as np
TRUST={'clear':1.,'check first':.7};MOOD=.9;TOPIC={'growing':.9,'steady':.8};SPLIT={'growing':.10,'steady':.25,'fading':.40}
GOAL={'views':0.,'balanced':.5,'engagement':1.}
WORTH={'short_mention':.7,'segment':1.,'full_video':2.,'youtube_short':.43}  # used only when several ad types compete: same ratio as their market price for each view
S=dict(repeat=1.,max_share=.4,max_posts=2)
def num(x):
    try:x=float(x)
    except(TypeError,ValueError):return None
    return None if x!=x else x
def worth(c,goal,usual,many):
    """usual: normal like+comment rate for the ad type. Returns None if the creator cannot be booked."""
    a=c['audit']
    if a['label']=='hold' or a['fit']=='poor' or not num(c['views']) or not num(c['price']):return None
    f=TRUST[a['label']]*(MOOD if c.get('cold') else 1);f*=1 if c['main'] else TOPIC.get(c['trend'],0)
    r=num(c.get('rate'))or .7*usual
    if not a.get('engagement_allowed',True):r=min(r,usual)  # odd likes give no advantage
    g=GOAL[goal];f*=(max(r,.05*usual)/usual)**g
    return c['views']*f*(WORTH[c['format']]**(1-g) if many else 1)  # a like is a like on every ad type, so the ad-type weight fades as the goal moves to engagement
def plan(C,budget,goal='views',main_trend='steady',related=True,must=(),keep_out=(),s=S):
    """C: one dict per creator, ad type and topic: id, format, topic, main, trend, views, price, rate, cold, audit. Each creator is booked for one ad type and topic only."""
    fm=sorted({c['format'] for c in C});usual={}
    for f in fm:
        r=sorted(x for x in(num(c.get('rate')) for c in C if c['format']==f) if x);usual[f]=r[len(r)//2] if r else 1.
    base=usual[fm[0]] if fm else 1.  # one yardstick when several ad types compete
    out,I=[],[]
    for c in C:
        if c['id'] in keep_out:continue
        if not c['main'] and not related:continue
        w=worth(c,goal,base if len(fm)>1 else usual[c['format']],len(fm)>1)
        if not w:
            if c['main']:out.append((c['id'],'; '.join(c['audit']['reasons']) or 'No price or forecast'))
            continue
        I.append((w,c))
    cap=SPLIT.get(main_trend,.25)*budget;picks={};left=budget;side=0.
    items=[(w/c['price'],w,1,c) for w,c in I]+[(w*s['repeat']/c['price'],w*s['repeat'],2,c) for w,c in I if s['max_posts']>1 and c['audit']['label']=='clear']
    items.sort(key=lambda x:(x[3]['id'] not in must,-x[0],x[2]))
    for q,w,k,c in items:
        p=picks.get(c['id'])
        if (k==1)==bool(p) or (p and p['c'] is not c):continue
        cost=c['price']
        if cost>left or (cost*k>budget*s['max_share'] and c['id'] not in must) or (not c['main'] and side+cost>cap):continue
        left-=cost;side+=0 if c['main'] else cost;picks[c['id']]=dict(c=c,posts=k,cost=cost*k,worth=w*k)
    if not picks:  # small budget: better one creator than an empty plan
        for q,w,k,c in items:
            if k==1 and c['price']<=budget and c['main']:picks[c['id']]=dict(c=c,posts=1,cost=c['price'],worth=w);left-=c['price'];break
    P=[]
    for i,p in picks.items():
        c=p['c'];chk=c['audit']['label']!='clear';why=[f"{round(c['views']):,} expected views for Rs {c['price']:,}"]
        if not c['main']:why.append(f"suggested topic: {c['topic']} ({c['trend']})")
        if chk:why.append('counted 30% lower and half paid after the check: '+'; '.join(c['audit']['reasons']))
        if c.get('cold'):why.append('audience colder than usual for months, counted 10% lower')
        P.append(dict(id=i,format=c['format'],topic=c['topic'],suggested=not c['main'],posts=p['posts'],price=c['price'],cost=p['cost'],pay_now=p['cost']/2 if chk else p['cost'],views=c['views']*p['posts'],rate=num(c.get('rate')),worth=p['worth'],label=c['audit']['label'],why=why))
    return dict(picks=P,left_out=out,money_left=left,spent=budget-left,predicted_views=sum(p['views'] for p in P),predicted_engagement=sum(p['views']*(p['rate'] or 0)/100 for p in P))
def few(C,budget,goal='views',limit=4,must=(),keep_out=(),s=S,steps=400):
    """The most worth from at most `limit` creators, on the product's own topic only. Same rules as plan(): at most max_posts each, none on hold, share of the budget capped."""
    share=max(s['max_share'],min(1.,1.2/limit));fm=sorted({c['format'] for c in C});m=len(fm)>1
    r=sorted(x for x in(num(c.get('rate')) for c in C) if x);usual=r[len(r)//2] if r else 1.;G={}
    for c in C:
        if not c['main'] or c['id'] in keep_out:continue
        w=worth(c,goal,usual,m)
        if not w:continue
        for k in range(1,(s['max_posts'] if c['audit']['label']=='clear' else 1)+1):
            if c['price']*k<=budget*(1 if c['id'] in must else share):G.setdefault(c['id'],[]).append((int(np.ceil(c['price']*k/budget*steps-1e-9)),w*k,k,c))
    F=[i for i in must if i in G][:limit];I=F+sorted((i for i in G if i not in F),key=lambda i:-max(o[1] for o in G[i]))
    B=np.full((limit+1,steps+1),-1.);B[0]=0;back=[]
    for i in I:  # one step per creator: skip them, or book one of their options
        N=np.full_like(B,-1.) if i in F else B.copy();K=np.full(B.shape,-1,int)
        for q,(cost,w,k,c) in enumerate(G[i]):
            if cost>steps:continue
            t=np.where(B[:-1,:steps+1-cost]>=0,B[:-1,:steps+1-cost]+w,-1.);old=N[1:,cost:];b=t>old;N[1:,cost:]=np.where(b,t,old);K[1:,cost:][b]=q
        if N.max()<0:return dict(picks=[],left_out=[],money_left=budget,spent=0,predicted_views=0,predicted_engagement=0)
        B=N;back.append(K)
    n,b=np.unravel_index(B.argmax(),B.shape);P=[]
    for i,K in zip(reversed(I),reversed(back)):
        q=K[n,b]
        if q>=0:cost,w,k,c=G[i][q];P.append((k,c,w));n-=1;b-=cost
    P=[dict(id=c['id'],format=c['format'],topic=c['topic'],suggested=False,posts=k,price=c['price'],cost=c['price']*k,pay_now=c['price']*k/(1 if c['audit']['label']=='clear' else 2),views=c['views']*k,rate=num(c.get('rate')),worth=w,label=c['audit']['label'],why=[]) for k,c,w in sorted(P,key=lambda x:-x[2])]
    left=budget-sum(p['cost'] for p in P)
    return dict(picks=P,left_out=[],money_left=left,spent=budget-left,predicted_views=sum(p['views'] for p in P),predicted_engagement=sum(p['views']*(p['rate'] or 0)/100 for p in P))
