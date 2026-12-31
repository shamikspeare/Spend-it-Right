"""What the manager wants, built up over the chat. Every field remembers who set it: the manager, a filter on the page, or our own assumption."""
from dataclasses import dataclass,field,asdict
from app import names,config
from app.text import AD,AUDIENCE,LANGUAGE,GOAL,rupees
from app.agents.trend_scout.category_tree import CATS
from app.planner.planner import ADS,MS
from app.planner.audience import channels
CATEGORIES=[c[1] for c in CATS];SIZES=['S+','S','A','B','C'];SUBJECTS=['betting','quick_money','adult','alcohol_tobacco_drugs','crime','politics','insults'];SEASONS=[s for s in MS['seasons'] if s!='Normal weeks']
NICHES=['Beauty and fashion','Education and science','Entertainment and comedy','Finance and business','Food','Gaming','Health and fitness','Lifestyle and vlogs','Tech','Travel']
LISTS=dict(ads=list(ADS),audience=list(AUDIENCE),language=list(LANGUAGE),sizes=SIZES,niches=NICHES,avoid=SUBJECTS)
# What any brand would want to stay away from, and more for young viewers and families. Used until the manager says otherwise, and shown as our assumption.
USUAL=['betting','adult','alcohol_tobacco_drugs'];YOUNG=USUAL+['crime']
@dataclass
class Brief:
    product:str|None=None;category:str|None=None;budget:float|None=None;goal:str='views';ads:list=field(default_factory=lambda:['segment']);audience:list=field(default_factory=list);language:list=field(default_factory=list);sizes:list=field(default_factory=list);niches:list=field(default_factory=list);avoid:list=field(default_factory=list)
    season:str|None=None;related:bool=True;max_creators:int|None=None;add:list=field(default_factory=list);remove:list=field(default_factory=list);quotes:list=field(default_factory=list);said:dict=field(default_factory=dict)
    def set(s,k,v,who='manager'):
        """Checks a value before it goes in. Returns True if something changed."""
        if k in LISTS:v=[x for x in LISTS[k] if x in (v or [])];v=v or (['segment'] if k=='ads' else [])
        elif k=='category' and v not in CATEGORIES or k=='goal' and v not in GOAL or k=='season' and v is not None and v not in SEASONS:return False
        elif k=='budget':
            if not v or not 1000<=v<=1e9:return False
        elif k=='max_creators' and v is not None and not 1<=v<=20:return False
        s.said[k]=who;new=getattr(s,k)!=v;setattr(s,k,v);return new
    def clear(s,k):
        d=Brief();s.said.pop(k,None);new=getattr(s,k)!=getattr(d,k);setattr(s,k,getattr(d,k));return new
    def fill_in(s):
        """Works out what the manager did not say but we need: what to avoid."""
        if 'avoid' not in s.said:s.avoid=[x for x in SUBJECTS if x in(YOUNG if set(s.audience)&{'kids','students','families'} else USUAL)]
    def ready(s):return bool(s.product and s.category and s.budget)
    def ids(s,codes):return tuple(i for i in map(names.private,codes) if i)
    def args(s):
        """The same brief in the planner's words."""
        q={(names.private(x['creator']),a):x['price'] for x in s.quotes for a in([x['ad']] if x.get('ad') else s.ads)}
        return dict(product=s.product,category=s.category,budget=s.budget,ads=tuple(s.ads),goal=s.goal,audience=channels(s.audience),language=tuple(s.language),sizes=tuple(s.sizes),niches=tuple(s.niches),avoid=tuple(s.avoid),season=s.season,related=s.related,max_creators=s.max_creators,must=s.ids(s.add),keep_out=s.ids(s.remove),quotes=q or None,today=config.PLAN_DATE)
    def shown(s):
        """What we understood, for the page. 'from' tells the manager what they said and what we assumed."""
        L=lambda d,v:', '.join(d.get(x,x) for x in v);R=[]
        def row(k,label,v,note=None):
            if v:R.append(dict(field=k,label=label,value=v,**{'from':{'manager':'you','filter':'filter'}.get(s.said.get(k),'assumed')},**(dict(note=note) if note else {})))
        row('product','Product',s.product);row('category','Topic',s.category);row('budget','Budget',s.budget and rupees(s.budget));row('ads','Ad type',L(AD,s.ads));row('goal','Aim',GOAL[s.goal])
        row('audience','Audience',L(AUDIENCE,s.audience),'Estimated from video titles');row('language','Language',L(LANGUAGE,s.language));row('sizes','Channel size',', '.join(s.sizes));row('niches','Niche',', '.join(s.niches));row('avoid','Avoid',', '.join(x.replace('_',' ') for x in s.avoid));row('season','Season',s.season)
        if not s.related:row('related','Topics','only the product\'s own topic')
        row('max_creators','Most creators',s.max_creators and str(s.max_creators));row('add','Must include',', '.join(s.add));row('remove','Leave out',', '.join(s.remove));row('quotes','Your quotes','; '.join(f"{x['creator']}: {rupees(x['price'])}" for x in s.quotes));return R
    def dump(s):return asdict(s)
    @classmethod
    def load(cls,d):return cls(**d) if d else cls()
