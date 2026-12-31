import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import sys,subprocess,api
from gap import *
from concurrent.futures import ThreadPoolExecutor
B=json.load(open(sys.argv[1]));t={c:tier(int(i['statistics'].get('subscriberCount',0))) for c,i in B.items() if int(i['statistics'].get('subscriberCount',0))>=6e4 and i['snippet'].get('country') in('IN',None)}
W=[c for c in t if c not in set(r.channel_id) and (t[c] in('S+','A') or (t[c]=='C' and B[c]['q']=='EN'))]
json.dump({c:M[t[c]] for c in W},open('nv.json','w'));print(subprocess.run(['python3','count.py','nv.json'],capture_output=True,text=True).stdout[-120:])
import importlib,count;C=json.load(open('cnt.json'));nn=lambda c:sum(x>180 for _,_,x in C.get(c,{}).get('v',[]))
W=[c for c in W if nn(c)>=M[t[c]]]
def f(c):return c,[i['snippet']['title'][:48] for i in api.get('playlistItems',part='snippet',playlistId='UULF'+c[2:],maxResults=4).get('items',[])]
with ThreadPoolExecutor(8) as x:
    for c,a in sorted(x.map(f,W),key=lambda k:(B[k[0]]['q'],t[k[0]])):print(B[c]['q'],t[c],c,nn(c),B[c]['snippet'].get('country'),B[c]['snippet']['title'],'|',' | '.join(a))
