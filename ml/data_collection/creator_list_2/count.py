import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
# usage: count.py ids.txt ; resumable cache cnt.json : cid -> {v:[[id,date,sec]],done:bool}
import api,re,json,os,sys,threading
from concurrent.futures import ThreadPoolExecutor
CUT='2024-12-27';F=f"{paths.work('planner_tests')}cnt.json"
C=json.load(open(F)) if os.path.exists(F) else {}
def sec(d):
    m=re.match(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?',d or 'PT0S');a=[int(x or 0) for x in m.groups()];return a[0]*86400+a[1]*3600+a[2]*60+a[3]
def page(c):
    s=C.setdefault(c,{'v':[],'tok':None,'done':False,'pages':0})
    if s['done']:return
    p=dict(part='contentDetails',playlistId='UULF'+c[2:],maxResults=50)
    if s['tok']:p['pageToken']=s['tok']
    j=api.get('playlistItems',**p)
    s['raw']=[[i['contentDetails']['videoId'],i['contentDetails'].get('videoPublishedAt','')] for i in j.get('items',[])]
    s['tok']=j.get('nextPageToken');s['pages']+=1
    if not s['tok'] or (s['raw'] and min(d or '9' for _,d in s['raw'])[:10]<CUT):s['done']=True
def dur():
    R=[(c,v,d) for c,s in C.items() for v,d in s.get('raw',[]) if d[:10]>=CUT]
    B=[R[i:i+50] for i in range(0,len(R),50)];U={}
    def f(b):
        for i in api.get('videos',part='contentDetails',id=','.join(v for _,v,_ in b),maxResults=50).get('items',[]):U[i['id']]=sec(i['contentDetails'].get('duration'))
    with ThreadPoolExecutor(12) as x:list(x.map(f,B))
    for c,v,d in R:
        if v in U:C[c]['v'].append([v,d,U[v]])
    for s in C.values():s.pop('raw',None)
def n(c):return sum(t>180 for _,_,t in C[c]['v'])
if __name__=='__main__':
    need=json.load(open(sys.argv[1])) # cid -> minimum
    try:
        for r in range(8):
            t=[c for c in need if c not in C or (not C[c]['done'] and n(c)<need[c])]
            if not t:break
            with ThreadPoolExecutor(16) as x:list(x.map(page,t))
            dur();json.dump(C,open(F,'w'));print('round',r,len(t),'units',api.used,flush=True)
    except api.Quota as e:print('QUOTA',e)
    json.dump({c:s for c,s in C.items() if 'raw' not in s},open(F,'w'))
    print('pass',sum(c in C and n(c)>=m for c,m in need.items()),'of',len(need))
