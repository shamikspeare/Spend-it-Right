import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import csv,os
D=f'{paths.CREATOR_LISTS}'
M={'S+':'10','S':'30','A':'30','B':'30','C':'18'}
b=open(D+'creators_india.csv','rb').read();r=list(csv.DictReader(b.decode().splitlines(True)));h=list(r[0])
for x in r:x['min_long_videos_2y']=M[x['tier']]
with open(D+'creators_india.csv','w',encoding='utf-8',newline='') as o:
    w=csv.DictWriter(o,h,lineterminator='\r\n' if b'\r\n' in b else '\n');w.writeheader();w.writerows(r)
if os.path.exists(D+'creators_under_60k.csv'):os.remove(D+'creators_under_60k.csv')
