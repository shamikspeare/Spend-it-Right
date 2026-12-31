"""Turns a plan into facts and plain sentences: why this plan, why each creator, where the three agents disagreed, what was given up and what could prove the plan wrong.
Each part returns a title and ready sentences with {tags}. The language model may reword them; if it is not available, these sentences are shown as they are."""
from app import names
from app.facts import Facts
from app.text import AD,SIZE,GOAL,rupees,views,count,percent,plural,subscribers
from . import bills,joint
LIMIT=dict(audience='audience',language='language',sizes='channel size',niches='niche')
AFTER_7_DAYS={'youtube_short':.80};LONG_7=.79;SHOWN=3
def split(p):return AFTER_7_DAYS.get(p['format'],LONG_7)
def per_view(cost,v):return f'₹{cost/v:.2f} a view' if v else 'no forecast'
def vs_usual(p):
    r=p['views']/p.get('posts',1)/p['usual_views'] if p['usual_views'] else 1.
    return 'about the same as their usual' if .9<=r<=1.1 else f'{abs(r-1)*100:.0f}% {"above" if r>1 else "below"} their usual' if r<2 else f'{r:.1f} times their usual'
def change(P,topic):
    x=round(float(P.scout.TR.loc[topic].forecast_change_pct));return 'about the same number of videos' if abs(x)<3 else f'{abs(x)}% {"more" if x>0 else "fewer"} videos'
def listed(x):return x[0] if len(x)==1 else ', '.join(x[:-1])+' and '+x[-1]
def gap(d,more='more expected views',fewer='fewer expected views'):return f'{count(abs(d))} {more if d>0 else fewer}'
def biggest(plan):return max(plan['picks'],key=lambda p:p['cost'])
def why(P,r,plan,F):
    x=r.args;n=len(plan['picks']);S=[]
    F.add('product','the product',x['product'],'manager').add('budget','the budget',rupees(x['budget']),'manager').add('category','topic the product belongs to',r.main,'calculation')
    F.add('n_creators','creators in the plan',plural(n,'creator'),'calculation').add('n_checked','creators compared for this plan',plural(plan['candidates'],'creator'),'calculation')
    F.add('total_cost','cost of the plan, simulated prices',rupees(plan['spent']),'simulated_price').add('total_views','expected views of the plan',views(plan['predicted_views']),'views_model')
    F.add('total_low','low end for the whole plan',count(plan['views_low']),'plan_range').add('total_high','high end for the whole plan',views(plan['views_high']),'plan_range')
    F.add('cost_per_view','simulated cost for each expected view',per_view(plan['spent'],plan['predicted_views']),'simulated_price').add('total_engagement','expected likes and comments',count(plan['predicted_engagement'])+' likes and comments','views_model')
    F.add('goal','what the plan aims for',GOAL[x['goal']],'manager').add('weeks','how far ahead topics are forecast','6 weeks','trend_model').add('trend','direction of the product topic',plan['trend'],'trend_model').add('trend_change','forecast for the product topic',change(P,r.main),'trend_model')
    S.append('This plan backs {n_creators} for {total_cost} and should bring {total_views}, with a likely range of {total_low} to {total_high}.')
    S.append('Out of {n_checked} we compared, these give the most trusted views for the money, at about {cost_per_view}.' if x['goal']=='views' else 'Out of {n_checked} we compared, these fit your aim of {goal} best for the money, with about {total_engagement}.')
    S.append('{category} is {trend}: we expect {trend_change} on it over the next {weeks}.')
    side=[p for p in plan['picks'] if p['suggested']]
    if side:
        F.add('side_cost','money on related topics',rupees(sum(p['cost'] for p in side)),'simulated_price').add('side_topics','related topics used',listed(sorted({p['topic'] for p in side})),'trend_model')
        S.append('{side_cost} goes to related topics ({side_topics}), where views cost less but viewers may care less about {product}.')
    return dict(id='why',title='Why this plan',sentences=S)
def creator(P,p,F,k):
    """Facts for one line of the bill, under keys that start with k."""
    F.add(k+'_name','creator',names.public(p['id']),'youtube').add(k+'_size','size of the channel',SIZE[p['size']],'youtube').add(k+'_subs','their subscribers on 27 December 2026',subscribers(p['subscribers'])+' subscribers','youtube').add(k+'_niche','their usual niche',p['niche'],'youtube').add(k+'_topic','topic they are booked for',p['topic'],'calculation')
    F.add(k+'_posts','posts booked',plural(p['posts'],AD[p['format']],AD[p['format']].replace('segment in a video','segments in videos').replace('shout-out in a video','shout-outs in videos').replace('full video','full videos').replace('Short','Shorts')),'calculation')
    F.add(k+'_price','price of one post',rupees(p['price']),'manager' if p['price_is']=='real quote' else 'simulated_price').add(k+'_cost','cost of all their posts',rupees(p['cost']),'manager' if p['price_is']=='real quote' else 'simulated_price')
    F.add(k+'_views','expected views of one post',views(p['views']/p['posts']),'views_model').add(k+'_low','low end for one post',count(p['low']),'views_model').add(k+'_high','high end for one post',views(p['high']),'views_model')
    F.add(k+'_vs_usual','expected views against their usual',vs_usual(p),'views_model').add(k+'_on_topic','their videos on this topic in two years',plural(p['videos_on_topic'],'Short' if p['format']=='youtube_short' else 'video'),'youtube')
    if p['label']!='clear':F.add(k+'_flag','what the auditor wants checked','; '.join(p['reasons'][:2]).lower(),'auditor').add(k+'_pay_now','paid before the check',rupees(p['pay_now']),'simulated_price')
def creators(P,r,plan,F):
    S=[]
    for i,p in enumerate(sorted(plan['picks'],key=lambda p:-p['cost'])[:SHOWN],1):
        k=f'c{i}';creator(P,p,F,k);few=p['videos_on_topic']<10
        S.append(f'Back {{{k}_name}} with {{{k}_posts}} on {{{k}_topic}}'+(f' at {{{k}_price}} each: {{{k}_views}} a post, ' if p['posts']>1 else f' for {{{k}_price}}: {{{k}_views}}, ')+f'{{{k}_vs_usual}}.')
        if p['label']!='clear':S.append(f'Pay {{{k}_pay_now}} first and the rest after checking this: {{{k}_flag}}.')
        elif few:S.append(f'I am less sure about this one, because they have only {{{k}_on_topic}} on it.')
        elif p['high']/p['low']>8:S.append(f'Their results swing a lot, so one post could land anywhere from {{{k}_low}} to {{{k}_high}}.')
    return dict(id='creators',title='Why these creators',sentences=S)
def without(P,r,who):
    """The same budget spent without one agent. Shows what that agent really changed."""
    x=r.args;C=r.C;f=lambda C,trend=r.trend[r.main],related=x['related']:joint.plan(C,x['budget'],x['goal'],trend,related,x['must'],x['keep_out'])
    if who=='auditor':return f([dict(c,audit=dict(c['audit'],label='clear')) for c in C])
    if who=='trend':return f(C,related=False)
    return f([dict(c,views=c['usual_views'] or 1) for c in C])
def moved(a,b):
    """Money that sits on other creators in plan b than in plan a."""
    B={(p['id'],p['format']):p['cost'] for p in b['picks']};return sum(max(0,p['cost']-B.get((p['id'],p['format']),0)) for p in a['picks'])
def agents(P,r,plan,F):
    """What each agent changed, and how clashes were settled."""
    S=[];x=r.args;here={p['id'] for p in plan['picks']};base=joint.plan(r.C,x['budget'],x['goal'],r.trend[r.main],x['related'],x['must'],x['keep_out']);seen={p['id'] for p in base['picks']}
    m=moved(plan,without(P,r,'intel'))
    if m>0:F.add('intel_moved','money that Influencer Intel moved away from creators picked on their usual views',rupees(m),'calculation');S.append('Influencer Intel moved {intel_moved} to creators whose next posts look better on this topic than their usual numbers suggest.')
    free=without(P,r,'auditor');lost=sorted((p for p in free['picks'] if p['id'] not in seen|here and p['label'] and next(c for c in r.C if c['id']==p['id'])['audit']['label']!='clear'),key=lambda p:-p['cost']);doubt=sorted((p for p in plan['picks'] if p['label']!='clear'),key=lambda p:-p['cost'])
    if lost:
        c=next(c for c in r.C if c['id']==lost[0]['id'] and c['format']==lost[0]['format'] and c['topic']==lost[0]['topic']);F.add('d1_name','creator the agents disagree on',names.public(c['id']),'youtube').add('d1_views','views Influencer Intel expects from one post',views(c['views']),'views_model').add('d1_flag','what the Campaign Auditor wants checked','; '.join(c['audit']['reasons'][:2]).lower(),'auditor')
        S.append('Influencer Intel wanted {d1_name}, with {d1_views} expected. The Campaign Auditor wants something checked first: {d1_flag}. '+('Trust comes first, so they are out until someone checks.' if c['audit']['label']=='hold' else 'I counted them lower for that, and other creators came out ahead.'))
    if doubt:
        p=doubt[0];F.add('d2_name','creator who is in the plan but needs a check',names.public(p['id']),'youtube').add('d2_flag','what the Campaign Auditor wants checked','; '.join(p['reasons'][:2]).lower(),'auditor').add('trust_cut','how much lower a creator counts until checked',percent(100*(1-joint.TRUST['check first'])),'calculation')
        S.append('{d2_name} is in even though the Campaign Auditor wants this checked: {d2_flag}. I counted them {trust_cut} lower and held back half their money.')
    if not lost and not doubt:S.append('The Campaign Auditor found nothing that changes this plan.')
    side=[p for p in plan['picks'] if p['suggested']]
    if side:
        g=plan['predicted_views']-without(P,r,'trend')['predicted_views']
        if g>0:F.add('trend_gain','change in expected views from related topics',count(g)+' more expected views','calculation').add('side_limit','most of the budget that may go to related topics',percent(100*joint.SPLIT.get(plan['trend'],.25)),'calculation');S.append('Trend Scout let up to {side_limit} of the budget go to related topics that are not fading, which brings {trend_gain}.')
    if plan['trend']=='fading':S.append('It also says {category} is fading. {product} still belongs there, so most of the money stays, but more than usual may go elsewhere.')
    dead=[t for t,v in plan['related_topics'].items() if v=='fading'] if x['related'] else []
    if dead:F.add('faded','related topic that is fading',dead[0],'trend_model');S.append('{faded} is related too, but it is fading, so no money goes there.')
    return dict(id='agents',title='How the three agents shaped it',sentences=S)
def most_followed(P,r):
    """What the same budget buys if you simply book the biggest channels on this topic."""
    b={}
    for c in r.C:
        if c['main'] and c['audit']['fit']!='poor' and c['id'] not in r.args['keep_out'] and(c['id'] not in b or c['views']>b[c['id']]['views']):b[c['id']]=c
    left=r.args['budget'];v=0;n=0
    for i in sorted(b,key=lambda i:-P.c.subscribers[i]):
        if b[i]['price']<=min(left,joint.S['max_share']*r.args['budget']):left-=b[i]['price'];v+=b[i]['views'];n+=1
    return dict(views=v,creators=n,spent=r.args['budget']-left)
def given_up(P,r,plan,F):
    S=[];picked={p['id'] for p in plan['picks']};m=most_followed(P,r)
    if m['creators']:
        d=plan['predicted_views']-m['views'];F.add('famous_views','expected views if the budget went to the most-followed creators instead',views(m['views']),'views_model').add('famous_gap','difference to this plan',gap(-d),'calculation')
        S.append('You give up the most famous names. Booking the most-followed creators with the same budget should bring {famous_views}, so {famous_gap}.')
    out=[c for c in r.C if c['main'] and c['id'] not in picked and c['audit']['label']!='hold' and c['audit']['fit']!='poor']
    if out:
        c=max(out,key=lambda c:c['views']);F.add('left_name','creator with the most expected views who is not in the plan',names.public(c['id']),'youtube').add('left_views','their expected views for one post',views(c['views']),'views_model').add('left_price','their price for one post',rupees(c['price']),'simulated_price').add('left_per_view','their simulated cost for each view',per_view(c['price'],c['views']),'simulated_price')
        S.append('The biggest single audience left out is {left_name}: {left_views} for {left_price}, or {left_per_view}.')
    s=r.plans.get('safer')
    if s and s is not plan:
        d=plan['predicted_views']-s['predicted_views'];F.add('safer_views','expected views of the safer bill',views(s['predicted_views']),'views_model').add('safer_low','low end of the safer bill',count(s['views_low']),'plan_range').add('safer_gap','difference in expected views',gap(-d),'calculation')
        S.append('I also chose more expected views over certainty: the safer bill has {safer_gap}, with a low end of {safer_low}.')
    if plan['money_left']>.05*r.args['budget']:F.add('unspent','budget left over',rupees(plan['money_left']),'calculation');S.append('{unspent} stays unspent, because nobody else was worth it under your limits.');z=bills.tightest(P,r)
    if 'unspent' in F and z:F.add('limit','the limit that costs the most views',LIMIT[z['limit']],'manager').add('loose_gain','extra expected views without that limit',gap(z['plan']['predicted_views']-plan['predicted_views']),'calculation');S.append('Your limit on {limit} costs the most: without it the plan could have {loose_gain}.')
    return dict(id='given_up',title='What was given up',sentences=S)
def prove_wrong(P,r,plan,F):
    """Things the manager can look at later, each with a line that decides it."""
    b=biggest(plan);t=P.scout.TR.loc[r.main];S=[]
    F.add('days','days after posting','7 days','growth_curve').add('w_name','creator with the most money',names.public(b['id']),'youtube').add('w_views','views of their first post after a week that would show the forecast was too high',views(b['low']*split(b)),'growth_curve')
    S.append('If the first post from {w_name} has under {w_views} after {days}, the forecast was too high. Stop and replan before paying for more.')
    top=max(plan['picks'],key=lambda p:p['views']);share=top['views']/plan['predicted_views']
    if share>.2 and len(plan['picks'])>1:
        F.add('top_name','creator with the most expected views',names.public(top['id']),'youtube').add('top_share','their share of all expected views',percent(100*share),'views_model').add('top_left','expected views of the plan if they land at their low end',views(plan['predicted_views']-top['views']+top['low']*top['posts']),'calculation')
        S.append('{top_name} carries {top_share} of the expected views. If they land at their low end, the plan falls to {top_left}.')
    sim=[p for p in plan['picks'] if p['price_is']=='simulated']
    if sim:
        c=sum((max(p['price_high'] or p['price'],p['price']) if p['price_is']=='simulated' else p['price'])*p['posts'] for p in plan['picks']);F.add('dear_cost','cost of the same plan if every real quote comes in at the high end',rupees(c),'simulated_price').add('dear_fit','whether that still fits','over your budget' if c>r.args['budget'] else 'still within your budget','calculation')
        S.append('Prices are simulated. If real quotes come in at the high end, this plan costs {dear_cost}, which is {dear_fit}.')
    down=float(t.low_pct)
    if down<0:F.add('trend_floor','fall in weekly videos on the topic that is outside our forecast',f'more than {abs(down):.0f}%','trend_model');S.append('If weekly videos on {category} drop by {trend_floor} within {weeks}, our reading of the topic was wrong.')
    chk=[p for p in plan['picks'] if p['label']!='clear']
    if chk:F.add('held_back','money held back until numbers are checked',rupees(sum(p['cost']-p['pay_now'] for p in chk)),'simulated_price').add('n_check','creators to check first',plural(len(chk),'creator'),'auditor');S.append('{held_back} waits on a check of {n_check}. If their numbers do not hold up, do not pay it.')
    return dict(id='prove_wrong',title='What could prove this wrong',sentences=S)
def track(F):
    """How the models did on later posts, for questions such as 'how sure are you?'"""
    F.add('t_usual','our forecast error against the creator\'s usual views, 3,056 later videos, 28 Oct 2026','10% smaller','tests').add('t_llm','our forecast error against a language model\'s guess, 250 creators; the true gain could be anywhere from 0.5 to 15%','8% smaller','tests').add('t_range','how often the 80% range held for one post','75 to 84% of the time','tests').add('t_plan','past tests in which our picks beat the most-followed creators at the same budget and simulated prices; the seventh was won by one lucky viral Short','6 of 7 tests','tests')
def explain(P,r,which='best_fit'):
    """Facts and sections for one bill."""
    plan=r.plans[which];F=Facts()
    if not plan['picks']:return F,[dict(id='why',title='No plan fits',sentences=['No creator fits these limits and this budget. Raise the budget or remove a filter.'])]
    return F,[f(P,r,plan,F) for f in(why,creators,agents,given_up,prove_wrong)]
