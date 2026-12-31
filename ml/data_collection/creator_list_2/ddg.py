import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import requests,re,html,json,csv,random,time
D=f'{paths.CREATOR_LISTS}'
ids=[x for x in csv.DictReader(open(D+'creators_india.csv'))];S={}
w={x['channel_id'] for x in ids}
for f in('sball.jsonl','nc.jsonl'):
    for l in open(paths.work('collect')+''+f):
        j=json.loads(l)
        if j['id'] in w:S[j['id']]=j['snippet']['title']
random.seed(4);T=random.sample([x for x in ids if x['channel_id'] in S],20)
for k,x in enumerate(T):
    r=requests.get('https://html.duckduckgo.com/html/',params={'q':S[x['channel_id']]+' instagram followers','kl':'in-en'},timeout=30,headers={'User-Agent':'Mozilla/5.0 (compatible; research-script)'})
    t=re.sub(r'<[^>]+>','',html.unescape(' '.join(re.findall(r'class="result__(?:a|snippet)"[^>]*>(.*?)</a>',r.text,re.S))))
    print(k,r.status_code,len(r.text),'CAPTCHA' if 'anomaly' in r.text else '',S[x['channel_id']],'|',re.findall(r'[\d.,]+\s?[KMk]?\+?\s*(?:lakh|million)?\s*followers',t,re.I)[:5])
    if 'anomaly' in r.text or r.status_code!=200:
        print(re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',r.text))[:300]);break
    time.sleep(3)
