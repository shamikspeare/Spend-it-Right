import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import csv,json,collections,pandas as pd
from count import C,n
D=f'{paths.CREATOR_LISTS}'
TG={'S+':10,'S':25,'A':25,'B':30,'C':10};M={'S+':10,'S':30,'A':30,'B':30,'C':18}
r=pd.read_csv(D+'creators_india.csv',keep_default_na=False);r['n']=[n(c) if c in C else -1 for c in r.channel_id];r['ok']=r.n>=r.min_long_videos_2y
def tier(s):return 'S+' if s>=5e6 else 'S' if s>=1e6 else 'A' if s>=5e5 else 'B' if s>=1e5 else 'C'
