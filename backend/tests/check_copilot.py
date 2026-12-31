"""Checks of the co-pilot and the web service without a language model on the network. From backend/: python tests/check_copilot.py  (about 15 seconds)"""
import sys,re,json,tempfile,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
from app import names
from app.copilot import make,providers,store,money,understand,brief,explain
from app.copilot.conversation import text_of
from app.copilot.providers import Provider
from app.api.server import app
N=[0,0]
def ok(name,good,seen=''):
    N[0 if good else 1]+=1;print('ok ' if good else 'BAD',name,'' if good else seen)
# money, the way it is written in India
for t,v in {'We have ₹10 lakh.':1e6,'Cut the budget to ₹6,00,000':6e5,'1.5 cr':1.5e7,'50k only':5e4,'paanch lakh ka budget':5e5,'8-10 lakh':1e6,'I have 3 creators for a 5g phone':None,'20 lakh subscribers':None}.items():ok('money: '+t,money.amount(t)==v,money.amount(t))
b=brief.Brief();b.set('budget',1e6)
ok('a budget the manager never wrote is ignored',understand.new_budget('₹3 lakh','set','make it cheaper',1e6) is None)
ok('cut by 20%',understand.new_budget('20%','cut_by','cut it by 20%',1e6)==8e5);ok('dollars are not turned into rupees',understand.clean(dict(action='plan',budget_words='$5000',budget_how='set'),'I have $5000',b).cannot==['other_currency'])
class Pretend(Provider):
    """Copies the ready sentences and adds bad ones, to see that they are caught."""
    name='pretend';form={}
    def ask(s,system,user,schema,name,max_tokens=0):
        if name=='manager_message':return {**{k:None for k in schema['properties']},**dict(add=[],remove=[],quotes=[],clear=[],cannot=[]),**s.form}
        if name=='answer':return dict(known=True,answer=['This plan should bring {total_views}.','That is 3 rupees a view.'])
        return dict(opening=['I would back {n_creators} creators for {total_cost} and expect {total_views} views, from {total_low} to {total_high}.','We see {n_creators} checked creators here.','It will bring 50 lakh views to you.','They use fake followers, see {total_views}.','This has an {unknown_tag} in it.','Creator 0001 is great for this.','About fifty people will buy it.'])
m=Pretend();c=make(model=m,store=store.Files(pathlib.Path(tempfile.mkdtemp())));app.state.copilot=c
with TestClient(app) as w:
    A={'X-Visitor':'a1'};i=w.post('/api/chats',headers=A).json()['id'];url=f'/api/chats/{i}/messages';say=lambda form,**k:(setattr(m,'form',form),w.post(url,headers=A,json=k).json())[1]
    r=say(dict(action='plan',product='sunscreen',category='Skincare',other_category='Makeup',budget_words='₹10 lakh',budget_how='set',audience=['students']),text='We are launching a sunscreen for college students and we have ₹10 lakh.');t=text_of(r)
    ok('first message gives a plan straight away',r['kind']=='plan' and r['bills'][0]['total']['cost']['value']<=1e6)
    ok('invented numbers, blame, unknown tags and typed names are thrown out',not re.search('50 lakh|fake|unknown_tag|Creator 0001|fifty|checked creators',t) and r['written_by']=='language model',t[:300]);ok('a repeated unit is dropped (13 creators creators)',not re.search(r'\b(\w+) \1\b',t.split('\n')[0]) and 'views views' not in t,t[:300]);ok('it asks, because the other topic moves a lot of money',r['question']['field']=='category')
    ok('what to avoid is assumed and shown as assumed',[x['from'] for x in r['understood'] if x['field']=='avoid']==['assumed'])
    P=[p for x in r['sections'] for q in x['sentences'] for p in q];ok('every figure in the text has a source',all('source' in p or not re.search(r'\d',p['text']) for p in P));known={s['id'] for s in r['sources']};ok('every source used is listed',{p['source'] for p in P if 'source' in p}<=known)
    ok('up to three bills, best fit first',1<=len(r['bills'])<=3 and r['bills'][0]['id']=='best_fit');T=r['bills'][0];ok('lines add up to the totals',abs(sum(l['cost']['value'] for l in T['lines'])-T['total']['cost']['value'])<1 and abs(sum(l['views']['value'] for l in T['lines'])-T['total']['views']['value'])<1);ok('the range holds the forecast',T['total']['low']['value']<T['total']['views']['value']<T['total']['high']['value']);ok('prices are labelled simulated',T['prices']=='simulated')
    top=T['lines'][0]['creator'];r=say(dict(action='why_not',who='most_followed'),text='Why not someone more famous?');ok('why not: a reason and a rebuilt bill',r['kind']=='why_not' and [x['id'] for x in r['bills']][-1]=='with_creator');star=r['creator']
    r=w.post(url,headers=A,json=dict(press=dict(action='use_bill',bill='with_creator'))).json();ok('the rebuilt bill can be taken',star in [l['creator'] for l in r['bills'][0]['lines']])
    r=say(dict(action='plan',budget_words='₹6,00,000',budget_how='set'),text='Cut the budget to ₹6,00,000');ok('new budget, new bill, and what changed',r['bills'][0]['total']['cost']['value']<=6e5 and r['sections'][1]['id']=='changes');ok('says so when a wanted creator no longer fits',star in [l['creator'] for l in r['bills'][0]['lines']] or any(star in n for n in r['notes']),r['notes'])
    dear=r['bills'][0]['lines'][0]['creator'];r=say(dict(action='plan',remove_which='most_expensive'),text='remove the most expensive one');ok('a creator who is only described can be removed',dear not in [l['creator'] for l in r['bills'][0]['lines']])
    r=w.post(url,headers=A,json=dict(filters=dict(ads=['youtube_short']))).json();ok('Shorts filter',{l['ad'] for l in r['bills'][0]['lines']}=={'youtube_short'})
    r=say(dict(action='question'),text='What does a view cost?');ok('question: made-up part dropped',r['kind']=='answer' and '3 rupees' not in text_of(r))
    r=w.post(url,headers=A,json=dict(press=dict(action='approve'))).json();ok('approve',r['kind']=='approved' and 'not contacted' in text_of(r));full=w.get(f'/api/chats/{i}',headers=A).json();ok('the chat is saved',len(full['messages'])==16 and full['approved'],len(full['messages']))
    s=json.dumps(full,ensure_ascii=False)+pathlib.Path(c.store.dir/f'{i}.json').read_text();ok('no real id or name in the reply or the saved chat',not re.search(r'UC[\w-]{22}|watch\?v=',s) and not any(x in s for x in c.P.c.index))
    ok('other visitors cannot open the chat',w.get(f'/api/chats/{i}',headers={'X-Visitor':'b2'}).status_code==404 and w.get('/api/chats',headers={'X-Visitor':'b2'}).json()==[]);ok('bad input is refused',w.post(url,headers=A,json=dict(text='')).status_code==422 and w.post(url,headers=A,json=dict(filters=dict(ads=['tv']),text='')).status_code in(200,422) and w.post(url,headers=A,json=dict(oops=1)).status_code==422 and w.get('/api/chats/..%2f..%2fx',headers=A).status_code==404);ok('filters, sources, health',all(w.get('/api/'+x).status_code==200 for x in('filters','sources','health')))
print(f'{N[0]} ok, {N[1]} bad');sys.exit(1 if N[1] else 0)
