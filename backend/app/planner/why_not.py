"""'Why not this creator?' The planner looks for the real reason, in the order it would have ruled them out. If nothing rules them out, it rebuilds the bill with them in and compares."""
from app import names
from app.facts import Facts
from app.text import AD,SIZE,rupees,views,count,percent,plural
from . import bills,evidence,joint
from .planner import ADS
def find(P,r,kind,which='best_fit'):
    """A creator who is described but not named: most_followed, most_views, cheapest or next_best, among those who are not in the bill."""
    inn={p['id'] for p in r.plans[which]['picks']}|set(r.args['keep_out']);C=[c for c in r.C if c['main'] and c['id'] not in inn and c['audit']['fit']!='poor']
    if not C:return None
    key=dict(most_followed=lambda c:-P.c.subscribers[c['id']],most_views=lambda c:-c['views'],cheapest=lambda c:c['price'],next_best=lambda c:(c['audit']['label']=='hold',c['price']/c['views']))[kind];return min(C,key=key)['id']
def why_not(P,r,i,which='best_fit'):
    """Returns the answer as facts and ready sentences, and the bill with them in, if that is possible."""
    F=Facts();x=r.args;plan=r.plans[which];say=lambda why,S,alt=None:dict(reason=why,facts=F,sentences=S,with_creator=alt)
    F.add('who','the creator you asked about',names.public(i),'youtube').add('category','topic the product belongs to',r.main,'calculation').add('who_size','size of their channel',SIZE.get(P.c.tier[i],'unknown'),'youtube').add('who_niche','their usual niche',P.c.niche[i],'youtube')
    p=next((p for p in plan['picks'] if p['id']==i),None)
    if p:evidence.creator(P,p,F,'c1');return say('in_plan',['{who} is already in this bill, with {c1_posts} for {c1_cost}.'])
    if i in x['keep_out']:return say('you_removed',['You asked me to leave {who} out. Say "add {who}" and I will bring them back.'])
    if i in P.aud.index and P.c.meets_minimum[i]!='yes' or i not in P.aud.index:return say('not_checked',['{who} posts too few long videos for us to forecast or check, so I cannot recommend them.'])
    M=[c for c in r.C if c['id']==i];own=[c for c in M if c['main']]
    if not own:  # which limit removed them?
        A,_=P.candidates(x['product'],x['category'],ADS,related=False);A=[c for c in A if c['id']==i]
        if not A:return say('off_topic',['{who} has fewer than five recent videos on {category}, so we cannot say how a post on it would do. Their usual niche is {who_niche}.'])
        if x.get('sizes') and P.c.tier[i] not in x['sizes']:return say('size_filter',['{who} has {who_size}, which is outside the channel size you asked for.'])
        if x.get('niches') and P.c.niche[i] not in x['niches']:return say('niche_filter',['{who} is mainly a {who_niche} creator, which is outside the niches you asked for.'])
        F.add('who_ads','ad types they could do',' or '.join(sorted({AD[c['format']] for c in A})),'calculation');return say('ad_type',['{who} has no forecast or price for the ad type you chose. They could do a {who_ads}.'])
    c=max(own,key=lambda c:c['views']/c['price']);a=c['audit'];F.add('who_views','expected views of one post',views(c['views']),'views_model').add('who_low','low end for one post',count(c['low']),'views_model').add('who_high','high end for one post',views(c['high']),'views_model').add('who_price','price of one post',rupees(c['price']),'manager' if (i,c['format']) in (x.get('quotes') or {}) else 'simulated_price').add('who_ad','ad type',AD[c['format']],'calculation')
    F.add('who_per_view','their simulated cost for each expected view',evidence.per_view(c['price'],c['views']),'simulated_price').add('plan_per_view','cost for each expected view in this bill',evidence.per_view(plan['spent'],plan['predicted_views']),'simulated_price')
    if a['label']=='hold':F.add('who_flag','what the Campaign Auditor found','; '.join(a['reasons'][:3]).lower(),'auditor');return say('hold',['Influencer Intel expects {who_views} from {who}, but the Campaign Auditor found more than one sign worth checking: {who_flag}.','This is not an accusation. I would book them only after someone has checked their channel statistics.'])
    if a['fit']=='poor':F.add('who_misfit','why they do not suit this brand','; '.join(a['reasons']).lower(),'auditor');return say('poor_fit',['{who} does not suit what you asked for: {who_misfit}.'])
    if c['price']>x['budget']:F.add('budget','the budget',rupees(x['budget']),'manager');return say('too_expensive',['One post with {who} costs about {who_price}, which is more than the whole budget of {budget}.'])
    alt=bills.finish(P,bills.best(x,r.C,r.trend,tuple(x['must'])+(i,)),x,r.C,r.trend);q=next((p for p in alt['picks'] if p['id']==i),None);S=[];cap=joint.S['max_share'];big=c['price']>cap*x['budget'];dear=c['price']/c['views']>plan['spent']/max(plan['predicted_views'],1)
    if big:F.add('who_share','share of the budget that one post would take',percent(100*c['price']/x['budget']),'calculation').add('share_limit','most I put on one creator',percent(100*cap),'calculation');S.append('One post with {who} would take {who_share} of the budget. I keep any one creator under {share_limit}, so that one weak video cannot sink the campaign.')
    S.append('Their views also cost more: {who_views} for {who_price} is {who_per_view}, against {plan_per_view} across this bill.' if dear and big else 'Views from {who} cost more: {who_views} for {who_price} is {who_per_view}, against {plan_per_view} across this bill.' if dear else '{who} is good value: {who_views} for {who_price}, or {who_per_view}.')
    if a['label']=='check first':F.add('who_flag','what the Campaign Auditor wants checked','; '.join(a['reasons'][:2]).lower(),'auditor');S.append('The Campaign Auditor also wants this checked first: {who_flag}.')
    if q:
        d=alt['predicted_views']-plan['predicted_views'];gone=[p for p in plan['picks'] if p['id'] not in {q['id'] for q in alt['picks']}];same=abs(d)<.01*plan['predicted_views']
        F.add('new_views','expected views of the bill with them in',views(alt['predicted_views']),'views_model').add('new_cost','cost of the bill with them in',rupees(alt['spent']),'simulated_price').add('new_gap','what changes against the current bill','about the same expected views' if same else evidence.gap(d),'calculation')
        if gone:F.add('n_out','creators who would drop out',plural(len(gone),'creator'),'calculation')
        S.append('I rebuilt the bill with them in: {new_views} for {new_cost}, so {new_gap}'+(', and {n_out} would drop out.' if gone else '.'))
        S.append('It could pay off, but more of the result would rest on one person. Say "use that bill" if you accept that.' if d>0 and big else 'You may be right about them. Say "use that bill" to switch.' if d>0 and not same else 'If you want them for the brand, say "use that bill".')
    return say('value',S,alt if q else None)
