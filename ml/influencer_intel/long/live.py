"""Creator inputs for planning date 28 Dec 2026: same as build2.py, but no results exist yet and videos aged 7 to 30 days are scaled up to their expected 30-day count."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('views_long',__file__)
import numpy as np,pandas as pd
s=open(paths.near(__file__)+'build2.py').read()
def r(a,b):
    global s;assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
r('DS=[TEST-30*k for k in range(52)]','DS=[TEST]');r('or n>=len(ix) ','');r(' or T[n]>D+WIN or AG[ix[n]]<30','')
r("yy[k30:]+=rng.normal(0,1,k-k30)*sd;","")
i=s.index("        hh=h[-150:]");j=s.index("        R.append(r)");s=s[:i]+s[j:]
s=s[:s.index("E.to_pickle(dr+'/e.pkl')")]+"E.to_pickle(dr+'/e.pkl');print(E.shape)\n"
import sys;sys.argv=['x','now','2026-12-28','7'];exec(compile(s,'live','exec'))
