"""Public codes for creators. The brief asks us to hide creators' names in anything we submit, so a manager, the web page and the language model only ever see 'Creator 0413'.
The codes are random and not the same as the ones in our data. The list that joins them is made once and stays in data/private."""
import re,threading,numpy as np,pandas as pd
from app import config
FILE=config.LIVE/'copilot'/'public_codes.csv';_lock=threading.Lock();_m=None
def _load():
    global _m
    with _lock:
        if _m is None:
            ids=pd.read_csv(config.CREATORS).creator_id.tolist();d=pd.read_csv(FILE) if FILE.exists() else pd.DataFrame(dict(creator_id=[],code=[]));known=dict(zip(d.creator_id,d.code.astype(int)));new=[i for i in ids if i not in known]
            if new:  # new creators get unused numbers, old codes never change
                free=[n for n in range(1,max(len(ids),len(known))*2) if n not in set(known.values())][:len(new)]
                known.update(zip(new,(int(n) for n in np.random.default_rng().permutation(free))));FILE.parent.mkdir(parents=True,exist_ok=True);pd.DataFrame(dict(creator_id=list(known),code=list(known.values()))).to_csv(FILE,index=False)
            _m=(known,{v:k for k,v in known.items()})
    return _m
def public(i):return f'Creator {_load()[0][i]:04d}'
def private(code):
    """'Creator 0413', 'creator 413' or '413' -> our own id, or None."""
    n=re.fullmatch(r'\s*(?:creator)?\s*#?\s*(\d{1,4})\s*',str(code),re.I);return _load()[1].get(int(n.group(1))) if n else None
def mentioned(text):return [i for i in(private(m.group(1)) for m in re.finditer(r'creator\s*#?\s*(\d{1,4})',text,re.I)) if i]
