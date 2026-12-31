"""Step 4, explain: the planner's facts and ready sentences -> a colleague's words.
The language model may only point at figures and names with tags like {total_views}. Code fills them in, each with its source. A sentence with its own number, an unknown tag or an accusation is thrown away, and the ready sentence takes its place."""
import re
from app.facts import Facts,TAG,plain
from .providers import ModelError
NUMBER=re.compile(r"\d|₹|%|\b(?:two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|dozen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|lakhs?|crores?|million|half|double|twice|triple|thrice|percent|third|quarter)\b",re.I)
BLAME=re.compile(r'\b(?:fake|faked|fraud\w*|scam\w*|cheat\w*|bots?|guarantee\w*|definitely|certainly)\b',re.I);NAME=re.compile(r'\bcreator\s*#?\s*\d',re.I)
RULES='''You are the co-pilot of a brand manager in India who books YouTube creators. Talk like a capable colleague: plain, warm, short sentences, no jargon, no hype, no lists, no emojis. Say "I", and "you" for the manager.
Strict rules:
- Every figure, date, amount and creator name must be a tag copied from FACTS, such as {total_views}. Never write a digit, a number word or a creator's code yourself. The page replaces each tag with its text, so the sentence must read well with that text in place.
- Use a tag only for what it means. Say nothing that is not in FACTS or POINTS.
- Forecasts are expectations, not promises. Prices are simulated.
- A flag is something to check, never an accusation. Call a creator "they".
- One sentence per string, at most 30 words. The text of a tag already has its unit, so do not repeat the unit after it.'''
def _tags(x):return set(TAG.findall(x))
WHOSE=re.compile(r'^((?:c|q|d)\d)_')
def fine(sentence,F):
    """Is this sentence safe to show? One sentence may only carry the figures of one creator, so they cannot be mixed up, and must name them (except in an answer about a single creator, q1)."""
    if not isinstance(sentence,str) or not 8<=len(sentence)<=420:return False
    t=_tags(sentence);bare=TAG.sub(' ',sentence);who={m[1] for m in map(WHOSE.match,t) if m};return len(who)<2 and all(w+'_name' in t or w=='q1' and 'q2_name' not in F for w in who) and t<=set(F) and not re.search(r'[{}]',bare) and not NUMBER.search(bare) and not BLAME.search(bare) and not NAME.search(sentence)
TWICE=re.compile(r'\b([a-z]{4,})\W+(?:\w+\W+){0,2}\1\b',re.I)
def _good(sentences,F):
    """The sentences that are safe and, with the figures filled in, do not stutter ("13 creators creators")."""
    out=[]
    for q in sentences or []:
        q=q.strip() if isinstance(q,str) else ''
        if len(TAG.sub(' ',q).split())<3:continue
        if fine(q,F) and not TWICE.search(re.sub(r'Creator \d+','X',plain(F.fill(q)))):out.append(q)
    return out
def _strings(keys):return {'type':'object','properties':{k:{'type':'array','items':{'type':'string'}} for k in keys},'required':list(keys),'additionalProperties':False}
def done(sections,F):return [dict(id=x['id'],title=x['title'],sentences=[F.fill(q) for q in x['sentences']]) for x in sections]
# What the opening may use. Differences ("x fewer views") are left out: in tests the language model turned them round ("we lose x fewer views").
OPENING=['product','category','n_creators','total_cost','total_views','total_low','total_high','total_engagement','trend','side_cost','side_topics','c1_name','c1_topic','c1_vs_usual','c1_on_topic','c1_flag','d2_name','d2_flag','top_name','top_share','dear_cost','held_back']
MUST={'total_cost','total_views','total_low','total_high'}
WATCH='Watch for {warning}: that would mean the forecast was too high.'
def _ready_opening(F):
    S=['For {product}, I would back {n_creators} for {total_cost} and expect {total_views}, likely somewhere between {total_low} and {total_high}.']
    if 'top_name' in F:S.append('The result leans most on {top_name}, who carries {top_share} of the expected views.')
    return S+([WATCH] if 'warning' in F else [])
def opening(model,F,brief_text,request,never=()):
    """Three or four sentences that answer the manager directly, above the bill's details. never: patterns for things we cannot target, such as a city, so it cannot claim them. Returns the sentences and who wrote them."""
    if 'w_name' in F:F.add('warning','the first sign that the forecast was too high',f"fewer than {F['w_views'].shown} on the first post from {F['w_name'].shown} after {F['days'].shown}",'views_model')
    sheet='\n'.join(f'{{{k}}} = {F[k].shown} | {F[k].meaning}' for k in OPENING if k in F)
    ask=f'''The manager's brief: {brief_text}
Their message: """{request[:600]}"""

FACTS (tag = text | meaning)
{sheet}

The page already shows the full bill and the details. Write the opening above it: two or three sentences. The page adds the sign to watch for after them.
1. Who you would back and what to expect, with {{n_creators}}, {{total_cost}}, {{total_views}}, {{total_low}} and {{total_high}}.
2. Why this suits what they are selling and whom they want to reach.
3. Only if it helps: your biggest doubt.
The tag text already has its unit: write "back {{n_creators}} for {{total_cost}}", never "{{n_creators}} creators" or "{{total_views}} views".'''
    try:raw=model.ask(RULES.replace('FACTS or POINTS','FACTS'),ask,_strings(['opening']),'opening',900)
    except ModelError:return [F.fill(q) for q in _ready_opening(F)],'ready sentences'
    good=[q for q in _good(raw.get('opening'),F) if not any(re.search(rx,q,re.I) for rx in never)]
    if good and 'warning' in F:good=good[:3]+[WATCH]
    return ([F.fill(q) for q in good[:4]],'language model') if good and MUST<=set().union(*map(_tags,good)) else ([F.fill(q) for q in _ready_opening(F)],'ready sentences')
def answer(model,F,question,brief_text,quote=None):
    """A free question. Returns sentences, or None if the facts do not answer it."""
    schema=_strings(['answer']);schema['properties']['known']={'type':'boolean'};schema['required'].append('known')
    ask=f'The manager\'s brief: {brief_text}\n'+(f'They quote: {str(quote.get("text",""))[:300]}\n' if quote else '')+f'Their question: """{question[:600]}"""\n\nFACTS (tag = text | meaning)\n{F.sheet()}\n\nAnswer the question directly in at most four sentences, using only FACTS. Start with the plain answer, then the figure behind it. If FACTS do not answer it, set known to false and leave answer empty.'
    try:raw=model.ask(RULES.replace('FACTS or POINTS','FACTS'),ask,schema,'answer',1200)
    except ModelError:return None
    good=_good(raw.get('answer'),F);return [F.fill(q) for q in good] if raw.get('known') and good else None
