"""What the page gets: bills under public codes, every figure with its text and source. Our own ids, video ids and stored lists stay on the server."""
from app import names
from app.text import AD,SIZE,rupees,views,count,subscribers
from app.planner import evidence
from app.planner.bills import NAMES
def fig(value,shown,source):return dict(value=round(float(value),2),shown=shown,source=source)
def subs(n):return fig(n,subscribers(n),'youtube')
def _asks(p):return ['Look at the videos we flagged for this creator' if a.startswith('Look at these videos') else a for a in p['ask']]
def line(p):
    s='manager' if p['price_is']=='real quote' else 'simulated_price';one=p['views']/p['posts']
    return dict(creator=names.public(p['id']),niche=p['niche'],size=p['size'],size_text=SIZE[p['size']],subscribers=subs(p['subscribers']),ad=p['format'],ad_text=AD[p['format']],topic=p['topic'],related_topic=p['suggested'],topic_trend=p['trend'],posts=p['posts'],
      views=fig(p['views'],views(p['views']),'views_model'),views_per_post=fig(one,views(one),'views_model'),low=fig(p['low'],count(p['low']),'views_model'),high=fig(p['high'],count(p['high']),'views_model'),against_usual=dict(shown=evidence.vs_usual(p),source='views_model'),videos_on_topic=fig(p['videos_on_topic'],str(p['videos_on_topic']),'youtube'),
      price=fig(p['price'],rupees(p['price']),s),cost=fig(p['cost'],rupees(p['cost']),s),pay_now=fig(p['pay_now'],rupees(p['pay_now']),s),price_label='your quote' if s=='manager' else 'simulated',
      check=dict(label=p['label'],reasons=p['reasons'],notes=p['notes'],ask=_asks(p),source='auditor'))
def bill(i,plan):
    v=plan['predicted_views'];return dict(id=i,name=NAMES[i],lines=[line(p) for p in sorted(plan['picks'],key=lambda p:-p['cost'])],prices='simulated' if any(p['price_is']=='simulated' for p in plan['picks']) else 'your quotes',
      total=dict(creators=len(plan['picks']),posts=sum(p['posts'] for p in plan['picks']),views=fig(v,views(v),'views_model'),low=fig(plan['views_low'],count(plan['views_low']),'plan_range'),high=fig(plan['views_high'],count(plan['views_high']),'plan_range'),
        cost=fig(plan['spent'],rupees(plan['spent']),'simulated_price'),left=fig(plan['money_left'],rupees(plan['money_left']),'calculation'),engagement=fig(plan['predicted_engagement'],count(plan['predicted_engagement']),'views_model'),per_view=dict(shown=evidence.per_view(plan['spent'],v),source='simulated_price')))
def sources_in(x):
    """Every source id used anywhere in a reply."""
    if isinstance(x,dict):
        r={x['source']} if isinstance(x.get('source'),str) else set()
        for v in x.values():r|=sources_in(v)
        return r
    return set().union(*(sources_in(v) for v in x)) if isinstance(x,list) and x else set()
