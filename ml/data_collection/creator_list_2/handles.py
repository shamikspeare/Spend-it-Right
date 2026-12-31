import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import api,json,csv,re,collections
from concurrent.futures import ThreadPoolExecutor
D=f'{paths.CREATOR_LISTS}';C=json.load(open('cnt.json'));R=list(csv.DictReader(open(D+'creators_india.csv')))
ids=[x['channel_id'] for x in R];S={}
for f in('sball.jsonl','nc.jsonl'):
    for l in open(paths.work('collect')+''+f):
        j=json.loads(l)
        if j['id'] in ids:S[j['id']]=j['snippet']['description']
V=[v[0] for c in ids for v in sorted(C.get(c,{}).get('v',[]),key=lambda v:v[1],reverse=True)[:8]]
T=collections.defaultdict(list)
def f(b):return api.get('videos',part='snippet',id=','.join(b),maxResults=50).get('items',[])
with ThreadPoolExecutor(12) as x:
    for its in x.map(f,[V[i:i+50] for i in range(0,len(V),50)]):
        for i in its:T[i['snippet']['channelId']].append(i['snippet']['description'])
rx=re.compile(r'(?:instagram\.com|instagr\.am)/(?:_u/)?@?([A-Za-z0-9_][A-Za-z0-9_.]{1,29})',re.I);BAD={'p','reel','reels','tv','stories','explore','accounts','invites','channel','share'}
H={}
for c in ids:
    k=collections.Counter()
    for t in T[c]+[S.get(c,'')]:
        for h in dict.fromkeys(h.lower().rstrip('.') for h in rx.findall(t)):
            if h not in BAD:k[h]+=1
    if k:
        m=k.most_common(2);H[c]=dict(h=m[0][0],n=m[0][1],of=len(T[c]),tie=len(m)>1 and m[1][1]==m[0][1])
json.dump(H,open('handles.json','w'))
print('units',api.used,'have',len(H),'of',len(ids),'clear',sum(not h['tie'] for h in H.values()),'clear&>=3',sum(not h['tie'] and h['n']>=3 for h in H.values()))
ok=[x['channel_id'] for x in R if x['meets_minimum']=='yes'];print('passing',len(ok),'clear',sum(c in H and not H[c]['tie'] for c in ok))
