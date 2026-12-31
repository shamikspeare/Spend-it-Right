import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import requests,time,json
B='https://www.googleapis.com/youtube/v3/';used=0
class Quota(Exception):pass
def get(ep,**p):
    global used
    for k in range(5):
        try:r=requests.get(B+ep,params=paths.with_key(p),timeout=40)
        except requests.RequestException:time.sleep(2**k);continue
        used+=100 if ep=='search' else 1
        if r.status_code==200:return r.json()
        if r.status_code==403 and 'quota' in r.text.lower():raise Quota(r.text[:200])
        if r.status_code==404:return {}
        time.sleep(2**k)
    raise RuntimeError(ep+str(p)[:100])
