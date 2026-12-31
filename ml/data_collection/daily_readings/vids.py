import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
# usage: vids.py ids.json out.jsonl ; resumable; full API items with a reading timestamp
import api,json,os,sys,time
from concurrent.futures import ThreadPoolExecutor
ids=json.load(open(sys.argv[1]));o=sys.argv[2];done=set()
if os.path.exists(o):
    for l in open(o):done.add(json.loads(l)['id'])
T=[i for i in ids if i not in done];f=open(o,'a')
def g(b):
    j=api.get('videos',part='snippet,statistics,contentDetails,paidProductPlacementDetails',id=','.join(b),maxResults=50);t=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime());R=[]
    for i in j.get('items',[]):
        i['snippet'].pop('thumbnails',None);i['snippet'].pop('localized',None);i['t']=t;R.append(json.dumps(i,ensure_ascii=False))
    return R
q=0
with ThreadPoolExecutor(14) as x:
    fs=[x.submit(g,T[i:i+50]) for i in range(0,len(T),50)]
    for k in fs:
        try:
            for l in k.result():f.write(l+'\n')
        except (api.Quota,RuntimeError) as e:
            q+=1
            if q==1:print('ERR',str(e)[:150]);[z.cancel() for z in fs]
        except BaseException as e:q+=1
f.close();print('wanted',len(ids),'have',sum(1 for _ in open(o)),'failed batches',q,'units',api.used)
