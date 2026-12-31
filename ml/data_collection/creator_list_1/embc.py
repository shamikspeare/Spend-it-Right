import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import os,json,sys; os.environ['HF_HUB_DISABLE_XET']='1'
import numpy as np
from fastembed import TextEmbedding
N={}
for f in ('nc.jsonl','sball.jsonl'):
    for l in open(f): j=json.loads(l); N[j['id']]=j['snippet']['title']
have=set(json.load(open('Ec.json'))) if os.path.exists('Ec.json') else set()
T=[json.loads(l) for l in open('nt.jsonl')]; W=set(json.load(open('sets.json'))['ind'])
T=[j for j in T if j['cid'] not in have and j['cid'] in N and j['cid'] in W]
m=TextEmbedding('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')
E=np.array(list(m.embed([N[j['cid']]+'. '+'. '.join(t[:60] for t in j['t'][:8]) for j in T],batch_size=64)))
if have: E=np.vstack([np.load('Ec.npy'),E]); ids=json.load(open('Ec.json'))+[j['cid'] for j in T]
else: ids=[j['cid'] for j in T]
np.save('Ec.npy',E); json.dump(ids,open('Ec.json','w')); print(E.shape)
