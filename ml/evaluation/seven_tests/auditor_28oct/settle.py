"""How the three agents become one plan, and how clashes are settled. No model here, only rules in this order:
1 trust (Campaign Auditor)  2 predicted result for the money (Influencer Intel)  3 close calls (within 10%): engagement score, then topic trend (Trend Scout), then Instagram against YouTube.
A growing topic never cancels a warning and never raises predicted views. Prices are simulated and must be labelled so."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
import math
CLOSE=.10;T={'growing':0,'steady':1,'unknown':1,'fading':2}
def num(x): 
    try: x=float(x)
    except (TypeError,ValueError): return None
    return None if x!=x else x
def value(c,goal='views'):
    """goal 'views': expected views per rupee. goal 'engagement': expected likes and comments per rupee (views only if the rate is unknown: a low 0.5% is assumed)."""
    v=c['views']/c['price'];return v if goal=='views' else v*(num(c.get('engagement_rate')) or .5)/100
def insta(c):
    """Tie-break only, 0-100: better up to a ratio of 1, below 40 above it (an Instagram influencer, not a YouTuber), 50 if unknown."""
    r=num(c.get('instagram_to_youtube'))
    if r is None or r<=0: return 50
    l=math.log10(r);return 50+50*max(0,min(1,1+l/2)) if r<=1 else 40*max(0,1-l)
def tie(a,b):
    """Should b go before a, when both are nearly equal for the money? Returns the reason or None."""
    e=[num(x.get('engagement_score')) for x in(a,b)];e=[50 if x is None else x for x in e]
    e=[min(x,50) if not c['audit'].get('engagement_allowed',True) else x for x,c in zip(e,(a,b))]  # odd numbers give no advantage
    if abs(e[1]-e[0])>=10: return 'stronger engagement' if e[1]>e[0] else None
    if T[a['trend']]!=T[b['trend']]: return 'better topic trend' if T[b['trend']]<T[a['trend']] else None
    return 'better Instagram-to-YouTube balance' if insta(b)>=insta(a)+10 else None
def settle(cands,budget,max_share=.4,shortlist=20,overrule=(),goal='views'):
    """cands: dicts with id, views, low, high, price, trend (growing/steady/fading/unknown), audit, and if known engagement_rate, engagement_score, instagram_to_youtube. goal: views or engagement. overrule: ids the manager insists on.
    Returns picks, left out (with reasons), clashes in plain words, and money not used."""
    ok,out,clash=[],[],[]
    for c in cands:
        a=c['audit'];force=c['id'] in overrule;c=dict(c,trend=c.get('trend') if c.get('trend') in T else 'unknown')
        if not c['price'] or c['price']<=0 or not c['views'] or c['views']<=0: out.append((c['id'],'No price or view prediction'));continue
        if (a['label']=='hold' or a['fit']=='poor') and not force:
            out.append((c['id'],'; '.join(a['reasons']) or 'Poor fit'))
            if c['trend']=='growing' and a['label']=='hold': clash.append(f"{c['id']}: the topic is growing, but different checks agree the numbers look odd. Left out for now; you can overrule this.")
            continue
        if force and a['label']!='clear': clash.append(f"{c['id']}: kept because you asked, with half paid only after the numbers are checked.")
        ok.append(c)
    ok=sorted(ok,key=lambda c:-value(c,goal))[:shortlist];ok.sort(key=lambda c:(c['id'] not in overrule,-value(c,goal)))
    i=0
    while i+1<len(ok):  # close call; each creator moves at most one place, so a tie-break never beats clearly better value
        a,b=ok[i],ok[i+1];w=tie(a,b) if a['id'] not in overrule and value(b,goal)>=value(a,goal)*(1-CLOSE) else None
        if w: ok[i],ok[i+1]=b,a;clash.append(f"{b['id']} and {a['id']} were nearly equal for the money, so the one with the {w} goes first.");i+=1
        i+=1
    left,picks=budget,[]
    for c in ok:
        if c['price']>left: out.append((c['id'],'Did not fit the money left'));continue
        if c['price']>budget*max_share and c['id'] not in overrule: out.append((c['id'],f'One post would take over {max_share:.0%} of the budget'));continue
        risky=c['audit']['label']!='clear' or c['id'] in overrule and c['audit']['label']!='clear'
        posts=1 if risky else int(min(2,left//c['price'],max(1,budget*max_share//c['price'])));cost=posts*c['price'];left-=cost
        picks.append(dict(id=c['id'],posts=posts,cost=cost,pay_now=cost/2 if risky else cost,pay_after_check=cost/2 if risky else 0,views=c['views']*posts,low=c['low'],high=c['high'],why=c['audit']['reasons'],ask=c['audit']['ask'],notes=c['audit']['notes']))
        if risky and c['trend']=='growing': clash.append(f"{c['id']}: the topic is growing but the numbers need a look, so one post only, half paid now and half after the check.")
        if not risky and c['trend']=='fading': clash.append(f"{c['id']}: the topic is fading, but the predicted views for the money are still among the best, so they stay in. Post early.")
    if not picks:  # small budget: better one creator than an empty plan
        for c in ok:
            if c['price']<=budget:
                out=[o for o in out if o[0]!=c['id']];half=c['price']/2 if c['audit']['label']!='clear' else 0;left=budget-c['price']
                picks=[dict(id=c['id'],posts=1,cost=c['price'],pay_now=c['price']-half,pay_after_check=half,views=c['views'],low=c['low'],high=c['high'],why=c['audit']['reasons'],ask=c['audit']['ask'],notes=c['audit']['notes'])];clash.append('The budget only covers one creator, so the whole plan rests on one video.');break
        else: clash.append('Nobody fits this budget and brand. Raise the budget or widen the audience.')
    return dict(picks=picks,left_out=out,clashes=clash,money_left=left)
