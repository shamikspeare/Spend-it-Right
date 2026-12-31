"""Up to three bills for one goal. Best fit: the planner's own answer. Safer: only creators with clear numbers, chosen by the low end of their range. Fewer creators: the most from a handful of people.
A second or third bill is only offered if it is really different and better at the thing its name promises."""
from dataclasses import dataclass,field
from . import joint,plan_range
from .planner import check
NAMES={'best_fit':'Best fit','safer':'Safer views','fewer':'Fewer creators','with_creator':'With your creator'}
FILTERS=('ads','related','sizes','niches','language','audience','avoid','season','extras','quotes','today')
@dataclass
class Proposal:
    """Everything the three models said for one brief, and the bills made from it. Holds our own creator ids, so it never leaves the server."""
    args:dict;C:list;trend:dict;plans:dict=field(default_factory=dict)
    @property
    def main(s):return s.args['category']
def overlap(a,b):
    """Share of the money that two plans put on the same creator and ad type."""
    A,B=({(p['id'],p['format']):p['cost'] for p in x['picks']} for x in(a,b));t=max(sum(A.values()),sum(B.values()));return sum(min(A[k],B[k]) for k in A if k in B)/t if t else 1.
def finish(P,o,x,C,trend):
    r=P.result(o,C,trend,x['product'],x['category'],x['budget'],x['goal'],x['ads'],x.get('quotes'));r['views_low'],r['views_high']=plan_range.total(r['picks']);return r
def best(x,C,trend,must=None):
    must=tuple(x['must']) if must is None else must
    if x.get('max_creators'):return joint.few(C,x['budget'],x['goal'],x['max_creators'],must,x['keep_out'])
    return joint.plan(C,x['budget'],x['goal'],trend[x['category']],x['related'],must,x['keep_out'])
def safer(x,C,trend):
    real={(c['id'],c['format'],c['topic']):c['views'] for c in C};L=[dict(c,views=c['low']) for c in C if c['main'] and c['audit']['label']=='clear']
    o=joint.plan(L,x['budget'],x['goal'],trend[x['category']],False,x['must'],x['keep_out'],dict(joint.S,max_share=.25))
    for p in o['picks']:p['views']=real[p['id'],p['format'],p['topic']]*p['posts']
    o['predicted_views']=sum(p['views'] for p in o['picks']);o['predicted_engagement']=sum(p['views']*(p['rate'] or 0)/100 for p in o['picks']);return o
def propose(P,product,category,budget,ads=('segment',),goal='views',must=(),keep_out=(),max_creators=None,options=True,**f):
    """P: Planner. Creators in must and keep_out are our own ids. options=False makes only the best fit, for quick comparisons."""
    if set(f)-set(FILTERS):raise ValueError('unknown filter '+', '.join(set(f)-set(FILTERS)))
    check(budget,ads,goal,f.get('season'));f.setdefault('related',True)
    x=dict(product=product,category=category,budget=budget,ads=tuple(ads),goal=goal,must=tuple(must),keep_out=tuple(keep_out),max_creators=max_creators,**f)
    C,trend=P.candidates(product,category,ads,**f);r=Proposal(x,C,trend);b=r.plans['best_fit']=finish(P,best(x,C,trend),x,C,trend)
    if not options or not b['picks']:return r
    s=finish(P,safer(x,C,trend),x,C,trend)
    if s['picks'] and overlap(s,b)<.9 and s['predicted_views']>=.4*b['predicted_views'] and s['views_low']/s['predicted_views']>1.05*b['views_low']/b['predicted_views']:r.plans['safer']=s
    n=len(b['picks'])
    if n>=4 and not max_creators:
        w=finish(P,joint.few(C,budget,goal,max(2,min(4,n//2)),x['must'],x['keep_out']),x,C,trend)
        if w['picks'] and len(w['picks'])<n and w['predicted_views']>=.4*b['predicted_views']:r.plans['fewer']=w
    return r
LIMITS=('audience','language','sizes','niches')
def tightest(P,r):
    """If the manager's limits leave a quarter of the budget unspent: the one limit whose removal adds the most views, and that plan."""
    x=r.args;b=r.plans['best_fit']
    if b['money_left']<.25*x['budget']:return None
    T=[]
    for k in LIMITS:
        if x.get(k):y={**x,k:()};q=propose(P,options=False,**y).plans['best_fit'];T.append((q['predicted_views'],k,q))
    if not T:return None
    v,k,q=max(T,key=lambda t:t[0]);return dict(limit=k,plan=q) if v>1.15*b['predicted_views'] else None
