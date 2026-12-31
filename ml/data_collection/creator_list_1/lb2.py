import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import json,re,numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from collections import Counter
d=pd.read_pickle('d.pkl'); tp=d[d.cid.notna()].drop_duplicates('cid').set_index('cid').topics.fillna('')
F=['game','Food','Tourism','Technology','Health','Physical_fitness','Politics','Fashion','beauty','Knowledge','Humour','Music','Film','Television','Sport','Vehicle','Business','Society','Religion','Entertainment','Hobby','Lifestyle','Military','Performing','Pet']
def tf(t): return np.array([[float(f.lower() in str(x).lower()) for f in F] for x in t])
tr=pd.read_csv('Etr.csv'); X=np.hstack([np.load('Etr.npy')*4,tf(tr.channel_id.map(tp))*.6]); w=np.where(tr.labelled_by=='script',1,2)
m=LogisticRegression(C=1,max_iter=2000,class_weight='balanced').fit(X,tr.niche,sample_weight=w); C=list(m.classes_)
N={}
for f in ('sball.jsonl','nc.jsonl'):
    for l in open(f): j=json.loads(l); N[j['id']]=j
T={}
for l in open('nt.jsonl'): j=json.loads(l); T[j['cid']]=j
V={}
for l in open('vl.jsonl'): j=json.loads(l); V.setdefault(j['c'],[]).append(j)
ids=json.load(open('Ec.json')); E=np.load('Ec.npy')
top=[' '.join((N[i].get('topicDetails') or {}).get('topicCategories',[])) for i in ids]
P=m.predict_proba(np.hstack([E*4,tf(top)*.6])); L=np.log(P+1e-4)
B={'20':{'Gaming':3},'25':{'Political commentary':2.5},'27':{'Education and science':1},'28':{'Tech':1.5},'23':{'Entertainment and comedy':2},'24':{'Entertainment and comedy':1},'19':{'Travel':2},'10':{'Outside our niches':3},'17':{'Outside our niches':3},'2':{'Outside our niches':3},'1':{'Entertainment and comedy':.8,'Outside our niches':.8},'26':{'Beauty and fashion':.7,'Food':.7,'Health and fitness':.5},'22':{'Lifestyle and vlogs':.7}}
SC=[('hi','ऀ-ॿ'),('bn','ঀ-৿'),('pa','਀-੿'),('gu','઀-૿'),('or','଀-୿'),('ta','஀-௿'),('te','ఀ-౿'),('kn','ಀ-೿'),('ml','ഀ-ൿ')]
rows=[]
for k,i in enumerate(ids):
    v=V.get(i,[]); cat=Counter(x['cat'] for x in v).most_common(1); cat=cat[0][0] if cat else ''
    for n,b in B.get(cat,{}).items(): L[k,C.index(n)]+=b
    n=N[i]; t=T[i]['t']; txt=' '.join(t)+n['snippet']['description']
    sc=Counter({a:len(re.findall(f'[{r}]',txt)) for a,r in SC}); s,ct=sc.most_common(1)[0]; s=s if ct>15 else ''
    a=Counter(str(x['a']).split('-')[0] for x in v if x['a'] and x['a'] not in('zxx','en','en-IN','en-US','en-GB')).most_common(1); a=a[0][0] if a else ''
    a={'bh':'bho'}.get(a,a); en=sum(str(x['a']).startswith('en') for x in v)
    lang=s if s and s!='hi' else (a or s or (n.get('al') or '').split('-')[0] or ('en' if en else ''))
    rows.append((i,n['snippet']['title'],n['snippet'].get('country'),int(n['statistics']['subscriberCount']),int(n['statistics'].get('videoCount',0)),lang,cat,top[k],t))
Q=np.exp(L); Q/=Q.sum(1,keepdims=True); o=Q.argsort(1)
z=pd.DataFrame(rows,columns='cid name country subs nvid lang cat top titles'.split()); z['niche']=[C[x] for x in o[:,-1]]; z['p']=Q.max(1); z['n2']=[C[x] for x in o[:,-2]]; z['p2']=np.sort(Q,1)[:,-2]
org=z['name'].str.contains(r'\b(?:TV|News|Movies|Films?|Records|Studios?|Entertainment|Network|Channel \d|Digital|Cinema|Pictures|Bhakti|Music|Songs?|Sangeet|Cartoons?|Kids|Rhymes|Serial|HD|Bharat24|Hindustan|Zee|Sony|Star|Colors|ABP|Aaj Tak|NDTV|Republic|Times|Samachar|Television|Media|Live)\b',case=False)
z['org']=org|(z.nvid>12000); z.to_pickle('z2.pkl')
if __name__=='__main__':
    print(len(z),z.lang.value_counts().head(16).to_dict()); g=z[(z.p>=.4)]; print(pd.crosstab(g.niche,g.org)); r=g[~g.org&(g.country=='IN')]; print(pd.crosstab(r.niche,r.lang.where(r.lang.isin(['hi','en','']),'regional')))
