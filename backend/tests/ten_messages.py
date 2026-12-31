"""The co-pilot on 10 messages from a pretend manager. Checks that each one is read correctly and that no number is made up.
From backend/:  python tests/ten_messages.py            (needs GROQ_API_KEY in .env, about 5 minutes on Groq's free plan)
                python tests/ten_messages.py --offline  (simple rules only, no language model)
                python tests/ten_messages.py --only=B,D (only some chats, see CASES)
Results go to data/private/live/copilot/ten_messages_<model or offline>.json"""
import sys,json,re,time,tempfile,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from app import config,names
from app.copilot import make,providers,store
from app.copilot.conversation import text_of
IT='creator in the bill'
# (chat, message, what must be true: brief fields, kind of reply, or a note). Chats A to E run in order, so later messages build on earlier ones.
CASES=[('A','We are launching a sunscreen for college students and we have ₹10 lakh.',dict(kind='plan',category='Skincare',budget=1000000,audience=['students'])),
('A','Why not someone more famous?',dict(kind='why_not')),
('A','Cut the budget to ₹6,00,000',dict(kind='plan',budget=600000,category='Skincare')),
('A','Only Shorts please, no long videos',dict(kind='plan',ads=['youtube_short'],budget=600000)),
('B','bhai naya protein powder launch karna hai, paanch lakh ka budget hai, gym wale log target karne hain',dict(kind='plan',category=('Nutrition and weight loss','Fitness and gym'),budget=500000)),
('B','iska budget 20% kam kar do',dict(kind='plan',budget=400000)),
('B','Why is this creator in the plan?',dict(kind='answer',quote=IT)),
('C','We want people to notice us',dict(kind='question',asks='product')),
('D','Budget phone launch in Tamil Nadu, 12 lakhs, we want lots of comments and buzz. Nothing to do with betting.',dict(kind='plan',category='Mobile phones',budget=1200000,language=['ta'],goal='engagement',avoid=['betting'])),
('E','Face serum for women in Mumbai, around 8 lakh',dict(kind='plan',category='Skincare',budget=800000,notes=['gender','city']))]
def pieces(x):
    if isinstance(x,dict):
        if 'sentences' in x:
            for q in x['sentences']:yield from q
        else:
            for v in x.values():yield from pieces(v)
    elif isinstance(x,list):
        for v in x:yield from pieces(v)
def check(r,b,want,P,about=''):
    from app.copilot.understand import CANNOT
    bad=[]
    for k,v in want.items():
        if k=='kind':got=r['kind']
        elif k=='asks':got=(r.get('question') or {}).get('field')
        elif k=='notes':got=[n for n in v if CANNOT[n] in r['notes']]
        elif k=='quote':
            if about not in text_of(r):bad.append('the answer is not about the quoted creator')
            continue
        else:got=b[k]
        ok=got in v if isinstance(v,tuple) else set(v)<=set(got) if k=='avoid' else got==v
        if not ok:bad.append(f'{k}: wanted {v}, got {got}')
    loose=[p['text'] for p in pieces(r.get('sections',[])) if 'source' not in p and re.search(r'\d',p['text'])]
    if loose:bad.append(f'number without a source: {loose}')
    private=json.dumps(r,ensure_ascii=False)
    if re.search(r'UC[\w-]{22}|watch\?v=',private) or any(i in private for i in P.c.index[:200]):bad.append('a private id got out')
    return bad
def main(off,only=None):
    m=providers.load('none' if off else None)
    if not off and not config.GROQ_API_KEY and config.LLM_PROVIDER=='groq':sys.exit('Put GROQ_API_KEY in .env first, or add --offline.')
    if hasattr(m,'wait'):m.wait=75
    c=make(model=m,store=store.Files(pathlib.Path(tempfile.mkdtemp())));chats={};out=[];good=0
    for n,(k,text,want) in enumerate(CASES,1):
        if only and k not in only:continue
        i=chats.setdefault(k,c.store.new()['id']);old=c.store.load(i)['state'].get('bill');q=None
        if want.get('quote')==IT and old:q=dict(text=f"{old['lines'][0]['creator']}, {old['lines'][0]['views']['shown']}",creator=old['lines'][0]['creator'])
        t=time.time();r=c.say(i,text,quote=q);bad=check(r,c.store.load(i)['state']['brief'],want,c.P,(q or {}).get('creator'))
        if not off and r['read_by']!='language model':bad.append('the language model did not answer: '+'; '.join(r['notes']))
        good+=not bad;out.append(dict(message=text,ok=not bad,problems=bad,read_by=r['read_by'],written_by=r.get('written_by'),seconds=round(time.time()-t,1),reply=text_of(r)));print(f"{n:>2}. {'ok ' if not bad else 'BAD'} {out[-1]['seconds']:>5}s  {text}"+''.join('\n        '+x for x in bad),flush=True)
    print(f'{good} of {len(out)} as expected')
    if only:return good==len(out)
    f=config.LIVE/'copilot'/f"ten_messages_{'offline' if off else re.sub(r'[^a-z0-9]+','-',config.LLM_MODEL.lower())}.json";f.parent.mkdir(parents=True,exist_ok=True);f.write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf-8');print('Replies saved in',f);return good==len(CASES)
if __name__=='__main__':sys.exit(0 if main('--offline' in sys.argv,next((a[7:].split(',') for a in sys.argv if a.startswith('--only=')),None)) else 1)
