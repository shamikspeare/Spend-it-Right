import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('comments',__file__)
import json,re,collections
rx=re.compile(r'([\d][\d.,]*)\s*([KMB]|lakh|crore)?\+?\s*followers',re.I)
m={'k':1e3,'m':1e6,'b':1e9,'lakh':1e5,'crore':1e7}
out={}
def user(l):
    r=re.search(r'instagram\.com/([A-Za-z0-9_.]+)',l or '');return r.group(1).lower().strip('.') if r else None
for l in open(f"{paths.work('planner_tests')}serp.jsonl"):
    d=json.loads(l);h=d['h'].lower().strip('.')
    for o in d['j'].get('organic',[]):
        t=o.get('title','')+' '+o.get('snippet','')
        own=user(o.get('link'))==h or f'(@{h})' in o.get('title','').lower()
        x=rx.search(t)
        if own and x and h not in out:
            n=x.group(1).replace(',','').rstrip('.')
            try: out[h]=(float(n)*m.get((x.group(2) or '').lower(),1),o.get('link'),t[:160]);break
            except ValueError: pass
json.dump(out,open(f"{paths.work('planner_tests')}f.json",'w'))
if __name__=='__main__':
    a=[json.loads(l) for l in open(f"{paths.work('planner_tests')}serp.jsonl")];print(len(a),len(out))
    n=0
    for d in a:
        h=d['h'].lower()
        if h not in out:
            n+=1
            if n<13: print('MISS',h,[(o.get('link','')[:60],o.get('title','')[:50],o.get('snippet','')[:110]) for o in d['j'].get('organic',[])[:3]])
