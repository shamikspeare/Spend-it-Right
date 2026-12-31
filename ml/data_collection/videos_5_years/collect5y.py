import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
# Latest 500 long videos (over 3 min) per creator, back to 2021-12-27. Resumable: finished creators are in done.json.
import requests,time,json,os,re,sys,threading,csv
from concurrent.futures import ThreadPoolExecutor
B='https://www.googleapis.com/youtube/v3/';CUT='2021-12-27';CAP=500;LONG=180
lock=threading.Lock();used=0;stop=False;BUDGET=int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else 9700 # units per run
class Quota(Exception):pass
def get(ep,**p):
    global used
    for k in range(8):
        if stop:raise Quota('stopped')
        if used>=BUDGET:raise Quota('own budget reached')
        try:r=requests.get(B+ep,params=paths.with_key(p),timeout=40)
        except requests.RequestException:time.sleep(2**min(k,4));continue
        with lock:used+=1
        if r.status_code==200:return r.json()
        if r.status_code==404:return {}
        x=r.text.lower()
        if r.status_code==403 and 'quota' in x and 'per minute' not in x:raise Quota(r.text[:300])
        time.sleep(15 if r.status_code in(403,429) else 2**min(k,4))
    raise RuntimeError(ep+str(r.status_code)+r.text[:150])
def sec(d):
    m=re.match(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?',d or 'PT0S');a=[int(x or 0) for x in m.groups()];return a[0]*86400+a[1]*3600+a[2]*60+a[3]
D=json.load(open('done.json')) if os.path.exists('done.json') else {}
def one(c):
    global stop
    tok=None;rows=[];n=0;listed=0;why='all'
    try:
        while True:
            p=dict(part='contentDetails',playlistId='UULF'+c[2:],maxResults=50)
            if tok:p['pageToken']=tok
            j=get('playlistItems',**p)
            k=[(i['contentDetails']['videoId'],i['contentDetails'].get('videoPublishedAt','')) for i in j.get('items',[])]
            ids=[v for v,d in k if d[:10]>=CUT];listed+=len(ids)
            if ids:
                q=get('videos',part='snippet,statistics,contentDetails,paidProductPlacementDetails',id=','.join(ids),maxResults=50);t=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
                G={i['id']:i for i in q.get('items',[])}
                for v in ids:
                    i=G.get(v)
                    if not i or sec(i['contentDetails'].get('duration'))<=LONG:continue
                    if n>=CAP:break
                    s=i['snippet'];s.pop('thumbnails',None);s.pop('localized',None);de=s.get('description','');s['description_length']=len(de);s['description']=de[:500];i['t']=t;rows.append(json.dumps(i,ensure_ascii=False));n+=1
            tok=j.get('nextPageToken')
            if n>=CAP:why='cap';break
            if not tok:break
            if k and min(d or '9' for _,d in k)[:10]<CUT:why='date';break
        with lock:
            f.write('\n'.join(rows)+('\n' if rows else ''));f.flush();D[c]=[n,listed,why];json.dump(D,open('done.json.tmp','w'));os.replace('done.json.tmp','done.json')
            if len(D)%100==0:print(len(D),'creators',sum(x[0] for x in D.values()),'videos',used,'units',flush=True)
    except Quota as e:
        if not stop:stop=True;print('QUOTA',e,flush=True)
    except Exception as e:print('ERR',c,repr(e)[:200],flush=True)
if __name__=='__main__':
    C=[x['channel_id'] for x in csv.DictReader(open(f'{paths.CREATOR_LISTS}creators_india.csv')) if x['meets_minimum']=='yes']
    T=[c for c in C if c not in D];f=open('long5y.jsonl','a')
    with ThreadPoolExecutor(14) as x:list(x.map(one,T))
    print('FINISHED',len(D),'of',len(C),sum(x[0] for x in D.values()),'videos',used,'units')
