"""Adds the simulated price and fame columns to creators_india.csv. Old text of every row is kept as it is; rerunning replaces only these columns."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('pricing',__file__)
import csv,io,sys,shutil,os,datetime,pandas as pd
F=f'{paths.CREATOR_LISTS}creators_india.csv';H=os.path.dirname(os.path.abspath(__file__))
SRC=next(p for p in(H+"/creator_prices.csv",H+"/../creator_prices.csv") if os.path.exists(p))
C=pd.read_csv(SRC,dtype=str,keep_default_na=False).set_index('creator_id')
V=['short_mention','segment','full_video','youtube_short','instagram_reel']
M={'fame_tag':'fame_tag','fame_score':'fame_score','fame_extra':'fame_extra',**{f'sim_price_{v}_{b}':f'{v}_{b}' for v in V for b in('low','usual','high')}}
raw=open(F,newline='').read();R=list(csv.reader(io.StringIO(raw)));nl='\r\n' if '\r\n' in raw else '\n'
h=R[0];keep=[i for i,x in enumerate(h) if x not in M];k=h.index('creator_id')
out=io.StringIO();w=csv.writer(out,lineterminator=nl);w.writerow([h[i] for i in keep]+list(M))
for r in R[1:]:w.writerow([r[i] for i in keep]+([C.at[r[k],c] for c in M.values()] if r[k] in C.index else ['']*len(M)))
b=os.path.join(os.path.dirname(F),'work','before_prices');os.makedirs(b,exist_ok=True);shutil.copy(F,f'{b}/creators_india_{datetime.datetime.now():%Y%m%d_%H%M%S}.csv')
assert open(F,newline='').read()==raw,'file changed while running, run again'
open(F+'.tmp','w',newline='').write(out.getvalue());os.replace(F+'.tmp',F);print('done',len(R)-1,len(keep)+len(M))
