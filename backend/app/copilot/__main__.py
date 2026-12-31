"""Try the co-pilot in a terminal, from backend/: python -m app.copilot"""
from . import make
from .conversation import text_of
c=make();i=c.store.new()['id'];print('Tell me what you are promoting and your budget. Empty line to stop.')
while True:
    try:t=input('\nYou: ').strip()
    except EOFError:break
    if not t:break
    r=c.say(i,t)
    for b in r.get('bills',[]):
        print(f"\n{b['name']}: {b['total']['views']['shown']} ({b['total']['low']['shown']} to {b['total']['high']['shown']}), {b['total']['cost']['shown']} {b['prices']}")
        if b['id'] in(r['selected'],'with_creator'):
            for l in b['lines']:print(f"  {l['creator']}  {l['niche']:<25}{l['posts']} x {l['ad_text']:<30}{l['views']['shown']:>18}{l['cost']['shown']:>12}  {l['check']['label']}")
    print('\n'+text_of(r))
