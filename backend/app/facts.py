"""A fact: one figure or name, how it is shown, and its source. The language model may only point at facts by key, such as {total_views}; code puts the text in."""
import re
from dataclasses import dataclass,asdict
from app import sources
TAG=re.compile(r'\{([a-z0-9_]+)\}')
@dataclass(frozen=True)
class Fact:
    key:str;meaning:str;shown:str;source:str
    def __post_init__(s):
        if s.source not in sources.SOURCES:raise ValueError('unknown source '+s.source)
class Facts(dict):
    def add(s,key,meaning,shown,source):s[key]=Fact(key,meaning,str(shown),source);return s
    def sheet(s):return '\n'.join(f'{{{f.key}}} = {f.shown} | {f.meaning}' for f in s.values())
    def fill(s,sentence):
        """'Expect {total_views}.' -> pieces the page can print, each figure with its source."""
        out=[];at=0
        for m in TAG.finditer(sentence):
            if m.start()>at:out.append(dict(text=sentence[at:m.start()]))
            f=s[m.group(1)];first=not sentence[:m.start()].strip() or sentence[:m.start()].rstrip()[-1:] in '.!?';out.append(dict(text=f.shown[:1].upper()+f.shown[1:] if first else f.shown,key=f.key,source=f.source,meaning=f.meaning));at=m.end()
        if at<len(sentence):out.append(dict(text=sentence[at:]))
        for a,b in zip(out,out[1:]):  # '13 creators' + ' creators for' -> '13 creators' + ' for'
            if 'key' in a and 'key' not in b:
                w=a['text'].split()
                for n in range(min(4,len(w)),0,-1):
                    m=re.match(r'\s+'+r'\s+'.join(map(re.escape,w[-n:]))+r'\b',b['text'],re.I)
                    if m and w[-n][0].isalpha():b['text']=b['text'][m.end():];break
        return [p for p in out if p['text']]
    def dump(s):return [asdict(f) for f in s.values()]
def plain(pieces):return ''.join(p['text'] for p in pieces)
