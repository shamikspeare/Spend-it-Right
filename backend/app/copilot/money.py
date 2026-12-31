"""Reads money the way managers in India write it: ₹10,00,000, 10 lakh, 10L, 1.5 cr, 50k, paanch lakh. The language model only copies the words; the number is worked out here."""
import re
UNIT={'lakhs':1e5,'lakh':1e5,'lacs':1e5,'lac':1e5,'l':1e5,'crores':1e7,'crore':1e7,'cr':1e7,'k':1e3,'thousand':1e3,'hazaar':1e3,'hazar':1e3,'million':1e6,'mn':1e6}
WORD={'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10,'twelve':12,'fifteen':15,'twenty':20,'twenty five':25,'thirty':30,'forty':40,'fifty':50,'hundred':100,'ek':1,'do':2,'teen':3,'char':4,'chaar':4,'paanch':5,'panch':5,'chhe':6,'saat':7,'aath':8,'nau':9,'das':10,'bees':20,'pachas':50,'dedh':1.5,'dhai':2.5}
U='|'.join(sorted(UNIT,key=len,reverse=True));W='|'.join(sorted(WORD,key=len,reverse=True));N=r'\d[\d,]*(?:\.\d+)?'
AMOUNT=re.compile(rf'(?P<cur>₹|\brs\.?|\binr\b)?\s*(?:(?P<a>{N})\s*(?:-|–|to|se)\s*(?=[₹\d]))?(?:₹|rs\.?)?\s*(?:(?P<n>{N})|\b(?P<w>{W})\b)\s*(?P<u>{U})?\b(?P<after>\s*(?:rupees|rs\b|inr\b|/-))?(?!\s*(?:%|subs|follow|view|like|comment|video|creator|student|people|user|download|customer))',re.I)
def amounts(text):
    """[(amount, the words)] for everything that is clearly money: a currency sign, a unit, or a plain number of 5,000 or more."""
    out=[]
    for m in AMOUNT.finditer(text or ''):
        n=float(m['n'].replace(',','')) if m['n'] else WORD[m['w'].lower()];u=(m['u'] or '').lower()
        if m['w'] and not u:continue
        v=n*UNIT.get(u,1)
        if m['cur'] or u or m['after'] or v>=5000:
            if v>0:out.append((v,m.group(0).strip()))
    return out
def amount(text):a=amounts(text);return a[0][0] if a else None
def share(text):
    """'20%', 'half', 'aadha' -> .2, .5, .5"""
    t=(text or '').lower();m=re.search(r'(\d+(?:\.\d+)?)\s*(?:%|percent|per cent)',t)
    if m:return float(m[1])/100
    for w,v in(('three quarter',.75),('quarter',.25),('third',1/3),('half',.5),('aadha',.5),('adha',.5),('double',1.)):
        if w in t:return v
def foreign(text):return bool(re.search(r'\$|\busd\b|\bdollars?\b|€|\beuros?\b|£',text or '',re.I))
