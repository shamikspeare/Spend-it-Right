import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import csv,json,time
F=f'{paths.CREATOR_LISTS}creators_india.csv';H=json.load(open(f"{paths.work('planner_tests')}handles.json"))
b=open(F,'rb').read();R=list(csv.DictReader(b.decode().splitlines(True)));h=list(R[0])
if 'instagram_handle' not in h:h.append('instagram_handle')
for x in R:
    k=H.get(x['channel_id']);x['instagram_handle']=k['h'] if k and not k['tie'] and k['n']>=2 else ''
import collections
c=collections.Counter(x['instagram_handle'] for x in R if x['instagram_handle']);print('shared',[(a,n) for a,n in c.items() if n>1][:20])
for x in R:
    if c[x['instagram_handle']]>3:x['instagram_handle']=''
with open(F,'w',encoding='utf-8',newline='') as o:
    w=csv.DictWriter(o,h,lineterminator='\r\n' if b'\r\n' in b else '\n');w.writeheader();w.writerows(R)
time.sleep(10);R=list(csv.DictReader(open(F)));print(len(R),len(R[0]),sum(bool(x['instagram_handle']) for x in R),sum(bool(x['instagram_handle']) and x['meets_minimum']=='yes' for x in R),[x['instagram_handle'] for x in R if x['instagram_handle']][:12])
