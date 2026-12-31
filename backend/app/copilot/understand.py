"""Step 1, understand: one message from the manager -> what to change in the brief and what they want now.
The language model fills a fixed form. It never plans, prices or predicts, and every number it copies is checked against the manager's own words."""
import json,re
from dataclasses import dataclass,field
from app import names
from app.agents.trend_scout.category_tree import CATS
from . import money
from .providers import ModelError
from .brief import CATEGORIES,LISTS,SEASONS
ACTIONS=['plan','why_not','question','use_bill','approve','other'];WHO=['named','most_followed','most_views','cheapest','next_best','real_name'];BILLS=['best_fit','safer','fewer','with_creator']
CANNOT={'gender':'We have no figures on viewers\' gender, only an estimate of the audience from video titles. The topic does most of that work: skincare or beard-care channels already reach the right people.',
'city':'YouTube does not publish where viewers live. I can choose creators by the language they speak, which is the closest we have to a region.',
'instagram':'This plan covers YouTube only. We have no forecast for Instagram.',
'real_name':'Creators\' names are hidden here, so I cannot look one up by name. Point at a creator in a bill, or describe them, for example "the biggest one you left out".',
'contact':'I do not contact creators. The plan gives you what you need to approach them yourself.',
'sales':'I can forecast views, likes and comments. We have no sales data, so I will not guess sales.',
'other_currency':'Please give amounts in rupees, so I do not have to guess an exchange rate.'}
WHICH=['most_expensive','fewest_views','least_certain','to_check']
CLEAR=['audience','language','sizes','niches','avoid','season','max_creators','add','remove','quotes']
def _null(*e):return {'type':['string','null'],'enum':[*e,None]}
def _many(e):return {'type':['array','null'],'items':{'type':'string','enum':list(e)}}
def _obj(**p):return {'type':'object','properties':p,'required':list(p),'additionalProperties':False}
TEXT={'type':['string','null']};CODES={'type':'array','items':{'type':'string'}}
SCHEMA=_obj(action={'type':'string','enum':ACTIONS},product=TEXT,category=_null(*CATEGORIES),other_category=_null(*CATEGORIES),budget_words=TEXT,budget_how=_null('set','cut_by','raise_by'),goal=_null('views','balanced','engagement'),
 **{k:_many(v) for k,v in LISTS.items()},season=_null(*SEASONS),related={'type':['boolean','null']},max_creators={'type':['integer','null']},add=CODES,remove=CODES,remove_which=_null(*WHICH),quotes={'type':'array','items':_obj(creator={'type':'string'},price_words={'type':'string'})},
 clear={'type':'array','items':{'type':'string','enum':CLEAR}},who=_null(*WHO),creator=TEXT,bill=_null(*BILLS),cannot={'type':'array','items':{'type':'string','enum':list(CANNOT)}})
SYSTEM='''You read one message from a brand manager in India who is planning paid posts with YouTube creators, and fill in a form. Messages may be English, Hindi or Hinglish. You never plan, price or predict.
Fill in only what THIS message says or clearly means. Use null or [] for everything else, even if the brief already has it.
action: plan = they give or change a goal, product, budget or limit. why_not = they ask why a creator is missing or say they expected someone else. question = any other question about the plan, a creator or how you work. use_bill = they choose one of the bills. approve = they accept the plan. other = greeting or unrelated.
product: short name of what is advertised, in English, without the brand.
category: the topic whose videos the buyers of this product watch, from the list for category (the names under niches are a different list). other_category: only if the product word has two really different meanings and the message does not settle it; else null.
budget_words: copy the manager's exact words for the total budget or the change, such as "₹10 lakh", "20%", "half". budget_how: set for a new total ("cut it to 6 lakh" is set), cut_by or raise_by for a change by an amount or share. Never fill in a budget they did not write.
goal: views = reach, awareness, get noticed. engagement = likes, comments, buzz, people talking. balanced = both. Null if they do not say.
ads: youtube_short = Shorts or reels. short_mention = shout-out or quick mention. segment = sponsored part inside a video. full_video = whole video about the product.
audience: only if they say who it is for, never guessed from the product. students = school or college. young_adults = Gen Z, youth, people in their twenties. professionals = office workers. families = parents, mothers, homemakers. patients = people with a health problem.
language: if they name a language, a state or a region, the languages spoken there: Tamil Nadu = ta, Kerala = ml, South India = ta, te, kn, ml. A Hindi-speaking state or all India = null.
sizes: S+ over 50 lakh subscribers, S 10-50 lakh, A 5-10 lakh, B 1-5 lakh, C 60,000-1 lakh. Small creators = B, C. Big or famous = S+, S.
avoid: subjects they do not want near the brand. related: false if they want only the exact topic, true if related topics are fine again.
add, remove: creator codes such as "Creator 0413" they want in or out. remove_which: if they describe whom to drop from the open bill instead: most_expensive, fewest_views, least_certain (widest range) or to_check (numbers in doubt). quotes: a price a creator really asked for. clear: limits they want dropped.
who: whom a why_not is about. named = a creator code (put it in creator). real_name = a real person or channel name. most_followed = the biggest or most famous. most_views = most expected views. next_best = unclear. A question why a creator IS in the plan is action question, not why_not. "this", "her" or "him" means the quoted creator.
bill: for use_bill or approve: best_fit, safer, fewer, or with_creator for the rebuilt bill with their creator in it.
cannot: list what they ask for that we do not have: viewers' gender (also when the target is women or men), a city, Instagram or other platforms, contacting creators, sales, another currency.'''
@dataclass
class Read:
    action:str='other';changes:dict=field(default_factory=dict);clear:list=field(default_factory=list);other_category:str|None=None;who:str|None=None;creator:str|None=None;bill:str|None=None;cannot:list=field(default_factory=list);which:str|None=None;by:str='language model'
def context(brief,quote,bill,pending):
    p=['Brief so far: '+json.dumps({r['label']:r['value'] for r in brief.shown() if r['from']!='assumed'},ensure_ascii=False)]
    if bill:p.append('Creators in the open bill: '+', '.join(l['creator'] for l in bill['lines']))
    if pending:p.append('Your last question to them: '+pending)
    if quote:p.append('They quote this from the page: '+str(quote.get('text',''))[:300]+(f" (about {quote['creator']})" if quote.get('creator') else ''))
    return '\n'.join(p)
def read(model,text,brief,quote=None,bill=None,pending=None):
    raw=model.ask(SYSTEM,context(brief,quote,bill,pending)+'\nMessage: """'+text[:1500]+'"""',SCHEMA,'manager_message',900);r=clean(raw,text,brief,quote)
    if r.changes.get('product') and not r.changes.get('category') and not brief.category:  # it named a topic that is not on our list: ask for that alone
        try:c=model.ask('Pick the topic whose YouTube videos the buyers of a product watch.','Product: '+r.changes['product']+'\nMessage: '+text[:500],_obj(category={'type':'string','enum':CATEGORIES}),'category',300).get('category')
        except ModelError:c=None
        c=c if c in CATEGORIES else nearest(c or '')
        if c:r.changes['category']=c
    return r
def new_budget(words,how,text,now):
    """The budget in rupees, worked out here. The words must really be in the message; if not, a single amount in the message is used."""
    w=(words or '').strip();there=bool(w) and re.sub(r'\s+',' ',w.lower()) in re.sub(r'\s+',' ',text.lower())
    if not there:
        a=money.amounts(text)
        if not w or len(a)!=1:return None
        w=a[0][1];how='set'
    s=money.share(w);v=money.amount(w)
    if how in('cut_by','raise_by') and now:
        d=s*now if s else v
        return None if not d else now-d if how=='cut_by' else now+d
    return v or (s*now if s and now and how=='set' else None)
# The language model is not steady on these two, so code looks for them as well. A named state decides the language.
CANNOT_WORDS=(('gender',r'\b(?:women|woman|men|man|female|male|girls|boys|ladies)\b'),('city',r'\b(?:mumbai|delhi|bangalore|bengaluru|chennai|kolkata|hyderabad|pune|jaipur|lucknow)\b'),('instagram',r'instagram|\binsta\b|facebook|tiktok'),('contact',r'\b(?:contact|email|call|message) (?:them|her|him|the creators?)'),('sales',r'how many (?:sales|units|orders)|\broi\b|\broas\b'))
_STATE=(('ta',r'tamil ?nadu'),('te',r'andhra|telangana'),('kn',r'karnataka'),('ml',r'kerala'),('mr',r'maharashtra'),('bn',r'west bengal'),('gu',r'gujarat\b'),('pa',r'punjab\b'))
def nearest(name):
    """The category that a slightly wrong name means, or None: 'Banking and loans' -> 'Banking, cards and loans'."""
    w=lambda s:set(re.findall(r'[a-z]{3,}',s.lower()))-{'and'};a=w(str(name));best=max(CATEGORIES,key=lambda c:len(a&w(c))/len(a|w(c)));return best if len(a&w(best))/len(a|w(best))>=.4 else None
def clean(raw,text,brief,quote=None):
    t=text.lower();raw['cannot']=(raw.get('cannot') or [])+(['other_currency'] if money.foreign(text) else [])+[k for k,rx in CANNOT_WORDS if re.search(rx,t)]
    raw['language']=[k for k,rx in _STATE if re.search(rx,t)] or (['ta','te','kn','ml'] if re.search(r'south india',t) else raw.get('language'))
    r=Read(raw.get('action') if raw.get('action') in ACTIONS else 'other');c=r.changes;q=(quote or {}).get('creator')
    if raw.get('product'):c['product']=str(raw['product']).strip()[:60]
    if raw.get('category') and raw['category'] not in CATEGORIES:raw['category']=nearest(raw['category'])
    if raw.get('product') and not raw.get('category') and not brief.category:raw['category']=topic_of(text)
    if raw.get('category') in CATEGORIES:
        c['category']=raw['category']
        if raw.get('other_category') in CATEGORIES and raw['other_category']!=raw['category']:r.other_category=raw['other_category']
    r.cannot=[x for x in dict.fromkeys(raw.get('cannot') or []) if x in CANNOT]
    if money.foreign(raw.get('budget_words') or ''):r.cannot=list(dict.fromkeys(r.cannot+['other_currency']))
    else:
        r.cannot=[x for x in r.cannot if x!='other_currency' or money.foreign(text)];b=new_budget(raw.get('budget_words'),raw.get('budget_how') or 'set',text,brief.budget)
        if b:c['budget']=b
    if raw.get('goal'):c['goal']=raw['goal']
    for k in LISTS:
        if raw.get(k):c[k]=raw[k]
    if raw.get('season') in SEASONS:c['season']=raw['season']
    if isinstance(raw.get('related'),bool):c['related']=raw['related']
    n=raw.get('max_creators')
    if n and (re.search(rf'\b{n}\b',text) or any(v==n and re.search(rf'\b{w}\b',text,re.I) for w,v in money.WORD.items())):c['max_creators']=int(n)
    code=lambda x:names.public(names.private(x)) if names.private(x) else None
    said=set(names.mentioned(text))|({names.private(q)} if q else set());real=lambda x:code(x) if names.private(x) in said else None  # only creators the manager wrote or quoted
    for k in('add','remove'):
        v=[x for x in(real(y) for y in raw.get(k) or []) if x]
        if v:c[k]=v
    Q=[dict(creator=real(x.get('creator','')),price=money.amount(x.get('price_words',''))) for x in raw.get('quotes') or [] if (x.get('price_words') or '§').lower() in text.lower()];Q=[x for x in Q if x['creator'] and x['price']]
    if Q:c['quotes']=Q
    r.which=raw.get('remove_which') if raw.get('remove_which') in WHICH else None
    r.clear=[k for k in raw.get('clear') or [] if k in CLEAR];r.bill=raw.get('bill') if raw.get('bill') in BILLS else None
    if r.action=='why_not':
        r.creator=real(raw.get('creator') or '') or (code(q) if q and raw.get('who') in(None,'named','next_best') else None);r.who='named' if r.creator else raw.get('who') if raw.get('who') in WHO and raw['who']!='named' else 'next_best'
        if r.who=='real_name':r.cannot=list(dict.fromkeys(r.cannot+['real_name']))
    if r.action in('question','other') and (c or r.clear) and not set(c)<={'product','category'}:r.action='plan'
    return r
# ---- simple rules, for when no language model is available ----
_AD=(('youtube_short',r'\bshorts?\b|\breels?\b'),('short_mention',r'shout ?-?outs?|quick mention'),('full_video',r'full videos?|dedicated video|whole video'),('segment',r'segment|integration|long[- ]form|normal videos?'))
_AU=(('students',r'student|college|school|exam'),('kids',r'\bkids?\b|children|bacch'),('young_adults',r'gen ?z|youth|young|twenties'),('professionals',r'professional|office|working people'),('families',r'famil|parent|mother|\bmoms?\b|homemaker'),('patients',r'patient'))
_LA=(('hi',r'\bhindi\b'),('ta',r'tamil'),('te',r'telugu'),('kn',r'kannada'),('ml',r'malayalam'),('mr',r'marathi'),('bn',r'bengali|bangla'),('gu',r'gujarati'),('pa',r'punjabi'),('en',r'\benglish\b'))
_P=re.compile(r"(?:launch\w*|promot\w*|advertis\w*|sell\w*|market\w*|introduc\w*|campaign for|plan for|brand of|naya|nayi)\s+(?:a |an |our |the |my |some )?(?:new |naya |nayi )?(?P<p>[a-z][a-z0-9 '&-]{1,40}?)(?=\s+(?:for|to|with|and we|in|on|before|during|at|among|brand|ke liye|launch|karna|kar)\b|[.,;!?]|$)",re.I)
def topic_of(text):
    """The category whose example words appear in the text, longest match first."""
    t=text.lower();best=(0,None)
    for s,c,words,rx in CATS:
        for w in [c.lower()]+[x.strip().lower() for x in words.split(',')]:
            if len(w)>best[0] and re.search(rf'(?<!\w){re.escape(w)}s?(?!\w)',t):best=(len(w),c)
        m=re.search(rx,t)
        if m and len(m[0])>best[0]:best=(len(m[0]),c)
    return best[1]
def simple(text,brief,quote=None):
    t=text.lower();m=_P.search(text);raw=dict(action='plan',add=[],remove=[]);find=lambda T:[k for k,rx in T if re.search(rx,t)]
    if m and re.match(r'(?:in|on|for|at|with|to|by|from)\b',m['p'],re.I):m=None
    raw['product']=m['p'].strip() if m else None;raw['category']=topic_of(raw['product'] or '') or topic_of(text)
    if raw['category'] and not raw['product'] and not brief.product:
        w=next((x.strip() for s,c,words,rx in CATS if c==raw['category'] for x in words.split(',') if re.search(rf'(?<!\w){re.escape(x.strip().lower())}s?(?!\w)',t)),None);raw['product']=w or raw['category'].lower()
    if brief.product and not raw['product']:raw['category']=None
    a=money.amounts(text);sh=money.share(text)
    if a:raw['budget_words']=a[0][1];raw['budget_how']='set'
    elif sh and re.search(r'budget|cut|reduce|increase|raise|kam|double',t):raw['budget_words']=next((x for x in(re.search(r'\d+(?:\.\d+)?\s*(?:%|percent|per cent)|half|aadha|adha|quarter|third|double',t),) if x),[None])[0];raw['budget_how']='raise_by' if re.search(r'increase|raise|add|double|badha',t) else 'cut_by'
    raw['ads']=find(_AD) or None;raw['audience']=find(_AU) or None;raw['language']=['ta','te','kn','ml'] if re.search(r'south india',t) else find(_LA) or None
    if re.search(r'\bsmall(?:er)? (?:creator|channel|influencer)|micro',t):raw['sizes']=['B','C']
    elif re.search(r'\b(?:big|bigger|famous|large) (?:creator|channel|influencer)',t) and 'why' not in t:raw['sizes']=['S+','S']
    if re.search(r'engag|likes|comments|buzz|talk',t):raw['goal']='engagement'
    elif re.search(r'\bviews\b|reach|awareness|notice',t):raw['goal']='views'
    codes=re.findall(r'creator\s*#?\s*\d{1,4}',text,re.I)
    if re.search(r'why (?:not|no|isn|didn|did you (?:leave|skip)|is .* (?:not|missing))|kyun? nahi|kyu nahi',t):
        raw.update(action='why_not',product=None,category=None,sizes=None,goal=None,creator=codes[0] if codes else None,who='named' if codes else 'most_followed' if re.search(r'big|famous|follow|popular',t) else 'cheapest' if 'cheap' in t else 'most_views' if 'view' in t else 'next_best')
    elif re.search(r'\b(?:approve|approved|go ahead|looks good|final|done|theek hai|pakka)\b',t) and not a:raw['action']='approve'
    elif re.search(r'\b(?:use|switch to|take|choose|prefer)\b.*\b(?:bill|plan|one)\b',t) and not re.match(r'\s*(?:why|how|what|when|who)\b',t):raw.update(action='use_bill',bill='safer' if 'safe' in t else 'fewer' if 'few' in t else 'best_fit' if 'best' in t else 'with_creator',product=None,category=None)
    elif codes and re.search(r'\b(?:add|include|bring back)\b',t):raw['add']=codes
    elif re.search(r'\b(?:remove|drop|without|leave out|hata\w*)\b',t) and (codes or re.search(r'expensive|costl|mehng|fewest|least|suspicious|risk',t)):raw.update(remove=codes,remove_which=None if codes else 'most_expensive' if re.search(r'expensive|costl|mehng',t) else 'fewest_views' if 'view' in t else 'to_check' if 'suspicious' in t else 'least_certain')
    elif not any(raw.get(k) for k in('remove_which','product','category','budget_words','ads','audience','language','sizes','goal')):raw['action']='question' if '?' in text else 'other'
    elif '?' in text and re.search(r'^\s*(?:what|how|is|are|does|do|which|who|when|why)\b',t) and not raw.get('budget_words') and not raw['product']:raw['action']='question';raw.update({k:None for k in('ads','audience','language','sizes','goal','category')})
    r=clean(raw,text,brief,quote);r.by='simple rules'
    if money.foreign(text) and 'other_currency' not in r.cannot:r.cannot.append('other_currency');r.changes.pop('budget',None)
    return r
