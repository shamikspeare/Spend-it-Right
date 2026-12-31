"""One turn of the chat: understand -> ask only if the answer changes the plan -> plan -> explain.
The language model works at the two ends. Everything in between, and every number, comes from the planner."""
import logging,re,threading
from collections import OrderedDict
from app import names,sources
from app.facts import Facts,plain
from app.text import AD,AUDIENCE,GOAL,LANGUAGE,rupees,views,percent,plural
from app.planner import bills,evidence,why_not
from . import explain,understand,view
from .brief import Brief,CATEGORIES
from .providers import ModelError
ASK_BELOW=.5  # a question is worth asking if less than half the money would stay where it is
LIMIT_SAYS=dict(audience='audience',language='language',sizes='channel size',niches='niche')
class _Model:
    """The language model, called with the planner's lock let go, so that one slow answer does not hold up everybody else."""
    def __init__(s,model,lock):s.model=model;s.lock=lock;s.name=model.name
    def ask(s,*a,**k):
        s.lock.release()
        try:return s.model.ask(*a,**k)
        finally:s.lock.acquire()
class Copilot:
    def __init__(s,planner,model,store):s.P=planner;s._lock=threading.Lock();s.model=_Model(model,s._lock);s.store=store;s._plans=OrderedDict();s._chats={};s._door=threading.Lock()
    # ---- plans ----
    def plans(s,b,**change):
        a={**b.args(),**change};k=repr(sorted(a.items(),key=lambda x:x[0]))
        if k not in s._plans:s._plans[k]=bills.propose(s.P,**a)
        s._plans.move_to_end(k)
        while len(s._plans)>32:s._plans.popitem(last=False)
        return s._plans[k]
    def fill_in(s,messages):
        """Chats saved before subscriber counts were shown get them now."""
        for l in (l for m in messages for b in m.get('bills') or [] for l in b['lines'] if 'subscribers' not in l):
            i=names.private(l['creator'])
            if i in s.P.c.index:l['subscribers']=view.subs(s.P.c.subscribers[i])
        return messages
    # ---- the turn ----
    def say(s,chat_id,text='',quote=None,filters=None,choice=None,press=None):
        """text: the manager's words. quote: {text, creator, bill} for a quoted reply. filters: fields set on the page. choice: number of the answer they clicked under our last question. press: {action: approve or use_bill, bill} for a button."""
        with s._door:one=s._chats.setdefault(chat_id,threading.Lock())
        with one,s._lock:
            c=s.store.load(chat_id);st=c['state'];b=Brief.load(st.get('brief'));before=b.shown();old=st.get('bill');text=(text or '').strip()[:2000];r=understand.Read(by='page');notes=[];asked=st.get('pending');changed=[]
            if choice is not None:
                o=(asked or {}).get('choices') or []
                if not 0<=choice<len(o):raise ValueError('that answer is not on the list')
                r.action='plan';r.changes=dict(o[choice]['changes']);r.clear=list(o[choice].get('clear',[]));text=text or o[choice]['label']
            elif press:
                if press.get('action') not in('approve','use_bill') or press.get('bill') not in(None,*understand.BILLS):raise ValueError('unknown button')
                r.action=press['action'];r.bill=press.get('bill');text=text or ('Approve this plan' if r.action=='approve' else f"Use the bill: {bills.NAMES.get(r.bill,'')}")
            elif text:
                try:r=understand.read(s.model,text,b,quote,old,(asked or {}).get('text'))
                except ModelError as e:logging.getLogger('copilot').warning('language model: %s',e);r=understand.simple(text,b,quote);notes+=[] if st.get('told') else ['The language model is not available right now, so I read your message with simple rules. I may miss some details.'];st['told']=True
            if r.which and old:r.changes['remove']=r.changes.get('remove',[])+s._described(r.which,old)
            for k,v in r.changes.items():
                if s._apply(b,k,v,'manager'):changed.append(k)
            for k in r.clear:changed+=[k] if b.clear(k) else []
            for k,v in (filters or {}).items():
                if k not in('ads','audience','language','sizes','niches','avoid','goal','budget','season','related','max_creators'):raise ValueError('unknown filter '+k)
                if (b.clear(k) if v in(None,[],'') else b.set(k,v,'filter')):changed.append(k)
            if filters and not text:r.action='plan'
            if b.product:b.fill_in()
            st['pending']=None;out=s._act(c,st,b,r,text,quote,old,changed,asked)
            out.update(role='assistant',understood=b.shown(),planned_as_of=b.args()['today'],notes=[understand.CANNOT[x] for x in r.cannot]+notes+out.pop('notes',[]),read_by=r.by);out['sources']=sources.used(view.sources_in(out)|({'manager'} if any(x['from']=='you' for x in out['understood']) else set()))
            st['brief']=b.dump();c['title']=f"{b.product}, {rupees(b.budget)}" if b.product and b.budget else b.product or c['title'];c['messages']+=[dict(role='manager',text=text,quote=quote,filters=filters),out];s.store.save(c);return out
    def _described(s,which,bill):
        L=bill['lines']
        if which=='to_check':return [l['creator'] for l in L if l['check']['label']!='clear']
        key=dict(most_expensive=lambda l:l['cost']['value'],fewest_views=lambda l:-l['views']['value'],least_certain=lambda l:l['high']['value']/max(l['low']['value'],1))[which];return [max(L,key=key)['creator']] if L else []
    def _apply(s,b,k,v,who):
        if k in('add','remove'):
            other='remove' if k=='add' else 'add';new=[x for x in v if x not in getattr(b,k)];setattr(b,k,getattr(b,k)+new);setattr(b,other,[x for x in getattr(b,other) if x not in v]);b.said[k]=who;return bool(new)
        if k=='quotes':b.quotes=[q for q in b.quotes if q['creator'] not in {x['creator'] for x in v}]+[dict(x,ad=None) for x in v];b.said[k]=who;return True
        return b.set(k,v,who)
    def _act(s,c,st,b,r,text,quote,old,changed,asked):
        if r.action=='other' and not changed:
            return dict(kind='note' if b.ready() else 'question',sections=[],text='Hello! Tell me about your campaign in a sentence, and I will suggest who to back.' if not b.ready() else 'I can change the plan, explain a line or compare another creator. What would you like?',**(s._missing(st,b) if not b.ready() else {}))
        if not b.ready():return dict(kind='question',sections=[],**s._missing(st,b))
        if r.action=='why_not' and not changed:return s._why_not(st,b,r,text,quote)
        if not changed and old and (r.action=='question' or r.action=='plan' and '?' in text):return s._question(st,b,text,quote)
        if r.action=='use_bill' and not changed:return s._use(st,b,r,text,old)
        if r.action=='approve' and not changed and old:return s._approve(st,b,r)
        if not changed and old:return dict(kind='note',sections=[],text='The plan stays as it is.' if r.cannot else 'That is what this plan already does, so nothing changes.' if r.by=='page' or r.changes else 'I did not find anything in that which changes the plan. You can change the budget, the ad type, the audience, the language or the creators.')
        return s._plan(st,b,r,text,old,changed)
    # ---- missing or unclear ----
    def _missing(s,st,b):
        if not b.product:q=dict(field='product',text='What are you promoting'+(', and how much can you spend?' if not b.budget else '?'),choices=[])
        elif not b.category:q=dict(field='category',text=f'Which of these topics is closest to {b.product}?',choices=[dict(label=x,changes=dict(category=x)) for x in CATEGORIES])
        else:q=dict(field='budget',text=f'How much can you spend on {b.product} in total? Every bill depends on it.',choices=[])
        st['pending']=q;return dict(question=q)
    def _worth_asking(s,st,b,r,p):
        """At most one question with a plan, and only if the answer would move a lot of money. The plan under the likeliest reading is shown either way."""
        done=st.setdefault('asked',[]);best=p.plans['best_fit'];q=None
        if r.other_category and 'category' not in done:
            o=s.plans(b,category=r.other_category).plans['best_fit'];d=1-bills.overlap(best,o)
            if d>1-ASK_BELOW:q=dict(field='category',text=f'Is {b.product} closer to {b.category} or to {r.other_category}? I went with {b.category}. The other answer would move {percent(100*d)} of the money.',choices=[dict(label=x,changes=dict(category=x)) for x in(b.category,r.other_category)])
        if not q and best['picks'] and 'limit' not in done:
            z=bills.tightest(s.P,p)
            if z:q=dict(field='limit',text=f"Your {LIMIT_SAYS[z['limit']]} limit leaves {rupees(best['money_left'])} unspent. Shall I drop it? The plan could have {evidence.gap(z['plan']['predicted_views']-best['predicted_views'])}.",choices=[dict(label='Drop that limit',changes={},clear=[z['limit']]),dict(label='Keep it',changes={})])
        if not q and best['picks'] and 'goal' not in b.said and 'goal' not in done:
            d=1-bills.overlap(best,s.plans(b,goal='engagement').plans['best_fit'])
            if d>1-ASK_BELOW:q=dict(field='goal',text=f'What matters more to you: views, or likes and comments? I aimed for views. Aiming for likes and comments would move {percent(100*d)} of the money.',choices=[dict(label='Views',changes=dict(goal='views')),dict(label='Likes and comments',changes=dict(goal='engagement')),dict(label='Both',changes=dict(goal='balanced'))])
        if q:done.append(q['field']);st['pending']=q
        return dict(question=q)
    # ---- plan ----
    def _plan(s,st,b,r,text,old,changed):
        p=s.plans(b);which=st.get('selected') if st.get('selected') in p.plans else 'best_fit';plan=p.plans[which];F,S=evidence.explain(s.P,p,which);new=view.bill(which,plan);notes=[]
        if st.pop('approved',None):notes.append('This replaces the plan you approved. Approve again when you are happy with it.')
        for x in b.add:
            i=names.private(x)
            if i and i not in {q['id'] for q in plan['picks']}:w=why_not.why_not(s.P,p,i,which);notes.append(f'You asked for {x}, but they are not in this bill. '+plain(w['facts'].fill(w['sentences'][0])))
        if old and plan['picks']:
            x=s._changes(F,old,new,b,changed)
            if x:S.insert(0,x)
        by='ready sentences'
        if plan['picks']:
            top,by=explain.opening(s.model,F,s._words(b),text or 'They changed a filter on the page.',[rx for _,rx in understand.CANNOT_WORDS])
            for x in S:
                if x['id']=='why':x['sentences']=x['sentences'][1:]  # the opening says this
        S=explain.done(S,F)
        if plan['picks']:S.insert(0,dict(id='opening',title='',sentences=top))
        st.update(selected=which,bill=new,offer=None);return dict(kind='plan',bills=[view.bill(k,v) for k,v in p.plans.items()] if plan['picks'] else [],selected=which,sections=S,assumed=s._assumed(b),written_by=by,notes=notes,**s._worth_asking(st,b,r,p))
    def _changes(s,F,old,new,b,changed):
        a,z=({l['creator'] for l in x['lines']} for x in(old,new));dv=new['total']['views']['value']-old['total']['views']['value'];gone=[l['creator'] for l in old['lines'] if l['creator'] not in z];come=[l['creator'] for l in new['lines'] if l['creator'] not in a]
        if not gone and not come and abs(dv)<1:return dict(id='changes',title='What changed',sentences=['Nothing changes: the same creators still fit best.'])
        names_=lambda L:evidence.listed(L[:3]+([f'{len(L)-3} more'] if len(L)>3 else []));F.add('old_cost','cost of the earlier bill',old['total']['cost']['shown'],'simulated_price').add('old_views','expected views of the earlier bill',old['total']['views']['shown'],'views_model').add('views_gap','change in expected views',evidence.gap(dv) if abs(dv)>=.01*max(old['total']['views']['value'],1) else 'about the same expected views','calculation')
        S=['The bill goes from {old_cost} to {total_cost}, with {views_gap} than before.' if abs(dv)>=.01*max(old['total']['views']['value'],1) else 'The bill goes from {old_cost} to {total_cost}, with {views_gap}.']
        if old['total']['cost']['shown']==new['total']['cost']['shown']:S=['The bill still costs {total_cost}, with {views_gap}'+(' than before.' if abs(dv)>=.01*max(old['total']['views']['value'],1) else '.')]
        if gone:F.add('gone','creators who dropped out',names_(gone),'calculation');S.append('Out: {gone}.')
        if come:F.add('come','creators who came in',names_(come),'calculation');S.append('In: {come}.')
        return dict(id='changes',title='What changed',sentences=S)
    def _assumed(s,b):
        A=[]
        if 'ads' not in b.said:A.append(dict(field='ads',text=f'I assumed a {AD[b.ads[0]]}. Say "Shorts only" or "full videos" to change it.'))
        if 'goal' not in b.said:A.append(dict(field='goal',text=f'I aimed for {GOAL[b.goal]}.'))
        return A
    def _words(s,b):return '; '.join(f"{x['label']}: {x['value']}" for x in b.shown())
    # ---- pushback, questions, choosing, approving ----
    def _why_not(s,st,b,r,text,quote=None):
        p=s.plans(b);which=st.get('selected') if st.get('selected') in p.plans else 'best_fit'
        if r.who=='real_name':return dict(kind='why_not',sections=[],text='Point me to a creator by code, or describe them, and I will compare.')
        i=names.private(r.creator) if r.who=='named' and r.creator else why_not.find(s.P,p,r.who if r.who!='named' else 'next_best',which)
        if not i:return dict(kind='why_not',sections=[],text='Nobody else on this topic passes your limits. Remove a limit and I can compare more creators.')
        w=why_not.why_not(s.P,p,i,which);
        if w['reason']=='in_plan':return s._question(st,b,text,dict(quote or {},creator=names.public(i)))
        S=explain.done([dict(id='why_not',title=f'Why not {names.public(i)}?',sentences=w['sentences'])],w['facts']);st['offer']=names.public(i) if w['with_creator'] else None
        out=dict(kind='why_not',creator=names.public(i),reason=w['reason'],sections=S,written_by='ready sentences')
        if w['with_creator']:out.update(bills=[view.bill(which,p.plans[which]),view.bill('with_creator',w['with_creator'])],selected=which)
        return out
    def _question(s,st,b,text,quote):
        p=s.plans(b);which=st.get('selected') if st.get('selected') in p.plans else 'best_fit';plan=p.plans[which];F,S=evidence.explain(s.P,p,which);evidence.track(F);doubt=[names.public(q['id']) for q in plan['picks'] if q['label']!='clear'];F.add('n_clear','creators in this bill where the Campaign Auditor found nothing suspicious in the numbers',plural(len(plan['picks'])-len(doubt),'creator'),'auditor').add('to_check','creators in this bill with numbers that look unusual and should be checked',evidence.listed(doubt) if doubt else 'none of them','auditor');inside={q['id'] for q in plan['picks']};about=list(dict.fromkeys(names.mentioned(text)+([names.private(quote['creator'])] if (quote or {}).get('creator') and names.private(quote['creator']) else [])))[:2];extra=[]
        if len(about)==1 and about[0] not in inside and s.model.name=='none':return s._why_not(st,b,understand.Read('why_not',who='named',creator=names.public(about[0])),text)
        for n,i in enumerate(about,1):
            q=next((q for q in plan['picks'] if q['id']==i),None)
            if q:
                evidence.creator(s.P,q,F,f'q{n}');F.add(f'q{n}_per_view','their simulated cost for each expected view',evidence.per_view(q['cost'],q['views']),'simulated_price');extra.append(f'{{q{n}_name}} is booked for {{q{n}_posts}} on {{q{n}_topic}}: {{q{n}_views}} a post for {{q{n}_price}}, {{q{n}_vs_usual}}.');extra.append(f'That is {{q{n}_per_view}}, against {{cost_per_view}} across the whole bill. They have {{q{n}_on_topic}} on it to judge from, and one post could land anywhere from {{q{n}_low}} to {{q{n}_high}}.')
                if re.search(r'subscriber|follower|how big',text,re.I):extra.insert(0,f'{{q{n}_name}} has {{q{n}_subs}}.')
                if q['label']!='clear':extra.insert(0,f'One thing to check with {{q{n}_name}} before you pay in full: {{q{n}_flag}}.')
            else:
                w=why_not.why_not(s.P,p,i,which);F.update({k:v for k,v in w['facts'].items() if k not in F});extra+=w['sentences']
        if about:  # only their figures and the totals, so that nobody else's price ends up in the answer
            keep=('q','who','total_','plan_per','cost_per_view','n_creators','product','budget','trust_cut')
            for k in [k for k in F if not k.startswith(keep)]:F.pop(k)
        A=explain.answer(s.model,F,text,s._words(b),quote)
        if A and about and not any(p['text']==names.public(i) for q in A for p in q for i in about):A=None  # it must say whom it is about
        if A:return dict(kind='answer',sections=[dict(id='answer',title='',sentences=A)],written_by='language model')
        if extra:return dict(kind='answer',sections=[dict(id='answer',title='',sentences=[F.fill(q) for q in extra])],written_by='ready sentences')
        if re.search(r'\b(?:low end|go wrong|be wrong|risk\w*)\b',text,re.I) and plan['picks']:return dict(kind='answer',sections=explain.done([x for x in S if x['id']=='prove_wrong'],F),written_by='ready sentences')
        if re.search(r'\bwhy\b',text,re.I) and plan['picks']:return dict(kind='answer',sections=explain.done([x for x in S if x['id'] in('why','creators','agents')],F),written_by='ready sentences')  # the plan's own reasons
        return dict(kind='answer',sections=[],text='I do not have data that answers that, so I will not guess. I can explain a line of the bill, compare another creator or change the plan.',written_by='ready sentences')
    def _use(s,st,b,r,text,old):
        if r.bill=='with_creator' or (r.bill is None and st.get('offer')):
            if not st.get('offer'):return dict(kind='note',sections=[],text='There is no rebuilt bill yet. Ask me "why not" about a creator first.')
            s._apply(b,'add',[st['offer']],'manager');return s._plan(st,b,r,text,old,['add'])
        p=s.plans(b);k=r.bill or 'best_fit'
        if k not in p.plans:return dict(kind='note',sections=[],text=f'There is no "{bills.NAMES[k]}" bill for this brief, because it would not be better at anything.')
        st['selected']=k;return s._plan(st,b,r,text,old,['bill'])
    def _approve(s,st,b,r):
        p=s.plans(b)
        if r.bill in p.plans:st['selected']=r.bill
        which=st.get('selected') if st.get('selected') in p.plans else 'best_fit';plan=p.plans[which]
        if not plan['picks']:return dict(kind='note',sections=[],text='There is no plan to approve yet.')
        F,_=evidence.explain(s.P,p,which);S=['Approved: {n_creators} for {total_cost}, with {total_views} expected.','Ask every creator for a real quote before you pay. Prices here are simulated. Send me the quotes and I will redo the bill.' if any(x['price_is']=='simulated' for x in plan['picks']) else 'The prices are the ones you gave me.']
        chk=[names.public(x['id']) for x in plan['picks'] if x['label']!='clear']
        if chk:F.add('check_names','creators to check before the second half is paid',evidence.listed(chk),'auditor');S.append('Hold back {held_back} until the numbers of {check_names} are checked.')
        S+=['Look again {days} after the first posts. If {w_name} has under {w_views} on theirs, stop and replan.','I have not contacted anyone. That step is yours.'];st['approved']=which;st['bill']=view.bill(which,plan)
        return dict(kind='approved',bills=[st['bill']],selected=which,sections=[dict(id='approved',title='Plan approved',sentences=[F.fill(q) for q in S])],written_by='ready sentences')
def text_of(reply):
    """A reply as plain text, for the terminal and the tests."""
    L=[reply['text']] if reply.get('text') else []
    for x in reply.get('sections',[]):L+=([x['title']] if x['title'] else [])+['  '+plain(q) for q in x['sentences']]
    L+=['Assumed: '+a['text'] for a in reply.get('assumed',[])]+['Note: '+n for n in reply.get('notes',[])]
    if reply.get('question'):L.append('? '+reply['question']['text']+(' ['+' / '.join(o['label'] for o in reply['question']['choices'][:4])+']' if reply['question']['choices'] else ''))
    return '\n'.join(L)
