import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('planner_tests',__file__)
import sys;sys.argv=['x','oct'];from tables import *;from ev import *;from app.agents.trend_scout import category_lookup as lookup
T=pickle.load(open('tab_oct.pkl','rb'));eng=pd.read_csv('eng_oct.csv').set_index('creator_id').engagement_score;R=[];PK=[]
CASES=[('electric scooter',('segment',),'views',1e6),('sunscreen',('segment',),'views',1e6),('earbuds',('segment',),'views',1e6),('protein powder',('segment',),'engagement',1e6),('smartphone',('short_mention',),'balanced',5e5),('lipstick',('youtube_short',),'views',3e5),('credit card',('segment','youtube_short'),'balanced',1e6)]
for n,(p,fm,goal,B) in enumerate(CASES,1):
    q=lookup.look([p])[0];cat=NAMES[int(q.argmax())];lt=longs(cat,p);C=cands(T,cat,fm,lt);main=[c for c in C if c['main']];tr=T['trend'].get(cat,'unknown')
    OC=main if fm!=('youtube_short',) else [dict(c,main=True) for c in [dict(x) for x in cands(T,cat,fm,related=False)]]
    if 'youtube_short' in fm:  # the old layer found Shorts creators through their long videos
        l5=set(T['long'][cat].id);F=dict(T,short={**T['short'],cat:T['long'][cat][T['long'][cat].id.isin(T['price_short'])].assign(views=lambda d:d.id.map(pd.read_csv('shorts_oct.csv').set_index('creator_id').views))});OC=cands(F,cat,fm,lt,related=False)
    N=joint.plan(C,B,goal,tr);plans={'most followed':famous(OC if len(OC) else main,B),'old layer':old(OC,B,goal,T,cat,eng),'joint layer':N['picks'],'joint, own topic only':joint.plan(C,B,goal,tr,related=False)['picks']}
    print(f"{n} {p} -> {cat} ({tr}); {'+'.join(fm)}; {goal}; candidates own topic {len({c['id'] for c in main})}, with related {len({c['id'] for c in C})}; dropped for no later results {len({c['id'] for c in cands(T,cat,fm,lt,known=False) if c['main']})-len({c['id'] for c in main})}; related "+str({a:T['trend'].get(a) for a in A[cat]}))
    for k,P in plans.items():
        R.append(dict(test=n,product=p,ads='+'.join(fm),goal=goal,budget=B,plan=k,**score(P,T)))
        for x in P:
            r=T['real_'+WR[x['format']][1]].loc[x['id']];PK.append(dict(test=n,product=p,goal=goal,plan=k,creator=x['id'],ad_type=x['format'],topic=x['topic'],suggested_topic=x['suggested'],niche=T['niche'][x['id']],size=T['tier'][x['id']],posts=x['posts'],simulated_cost_rs=x['cost'],predicted_views=round(x['views']),real_views=round(r.v*x['posts']),real_likes_comments=round(r.e*x['posts']),auditor=x['label'],cold_audience=x['id'] in T['cold']))
R=pd.DataFrame(R);R.to_csv('t7_summary.csv',index=False);pd.DataFrame(PK).to_csv('t7_picks.csv',index=False);pd.set_option('display.width',250);print(R.round(0).to_string())
