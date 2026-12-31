import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import csv,time
F=f'{paths.CREATOR_LISTS}creators_india.csv'
b=open(F,'rb').read();R=list(csv.DictReader(b.decode().splitlines(True)));h=[c for c in R[0] if c not in('old_crm_label','is_indian')]
with open(F,'w',encoding='utf-8',newline='') as o:
    w=csv.DictWriter(o,h,extrasaction='ignore',lineterminator='\r\n' if b'\r\n' in b else '\n');w.writeheader();w.writerows(R)
time.sleep(10);R=list(csv.DictReader(open(F)));print(len(R),len(R[0]),list(R[0]))
