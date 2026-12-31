"""Saved chats, one JSON file each. Swap this class for a database later; the rest only uses these four functions. Creators appear under their public codes only."""
import json,re,uuid,datetime as dt
from app import config
now=lambda:dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
class Files:
    def __init__(s,folder=None):s.dir=folder or config.CHATS;s.dir.mkdir(parents=True,exist_ok=True)
    def _path(s,i):
        if not re.fullmatch(r'[0-9a-f]{32}',str(i)):raise KeyError(i)
        return s.dir/f'{i}.json'
    def new(s,owner=''):c=dict(id=uuid.uuid4().hex,owner=owner,title='New plan',created=now(),updated=now(),state={},messages=[]);s.save(c);return c
    def load(s,i):
        p=s._path(i)
        if not p.exists():raise KeyError(i)
        return json.loads(p.read_text(encoding='utf-8'))
    def save(s,c):c['updated']=now();p=s._path(c['id']);t=p.with_suffix('.tmp');t.write_text(json.dumps(c,ensure_ascii=False,default=float),encoding='utf-8');t.replace(p)
    def all(s,owner=''):
        R=[]
        for p in s.dir.glob('*.json'):
            try:
                c=json.loads(p.read_text(encoding='utf-8'))
                if c.get('owner','')==owner:R.append({k:c[k] for k in('id','title','created','updated')}|dict(approved=bool(c['state'].get('approved'))))
            except(ValueError,KeyError):continue
        return sorted(R,key=lambda c:c['updated'],reverse=True)
