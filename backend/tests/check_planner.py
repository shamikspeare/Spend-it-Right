"""18 rule checks on live plans, plus 3 wrong inputs. Run from backend/: python tests/check_planner.py"""
import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from app.planner.planner import Planner,ADS
from app.planner import joint
P=Planner();n=0
for a in(dict(budget=1e6),dict(budget=2e4),dict(budget=3e5,ads=('youtube_short',)),dict(budget=1e6,ads=ADS,goal='engagement'),dict(budget=1e6,sizes=('B','C'),related=False),dict(budget=1e6,language=('hi',),avoid=('betting',),season='Diwali')):
    for p,c in(('sunscreen','Skincare'),('stock app','Stock market and trading'),('dishwasher','TV and home appliances')):
        r=P.plan(p,c,today='2026-12-28',**a);q=r['picks'];assert r['spent']<=a['budget'] and len({x['id'] for x in q})==len(q);assert all(x['label']!='hold' and x['format'] in a.get('ads',('segment',)) for x in q);assert all(x['cost']<=.4*a['budget'] for x in q) or len(q)==1
        assert not a.get('sizes') or all(x['size'] in a['sizes'] for x in q);assert a.get('related',True) or not any(x['suggested'] for x in q);assert all(x['pay_now']==x['cost']/2 for x in q if x['label']!='clear');assert sum(x['cost'] for x in q if x['suggested'])<=joint.SPLIT.get(r['trend'],.25)*a['budget'];assert all(r['related_topics'][x['topic']]!='fading' for x in q if x['suggested']);n+=1;print(p,a,len(q),round(r['spent']))
for bad in(dict(ads=('tv',)),dict(goal='sales'),dict(budget=0)):
    try:P.plan('x','Skincare',**{'budget':1e5,**bad});assert False
    except ValueError:pass
print('ok',n)
