"""Scale videos younger than 30 days up to their expected 30-day count (views, likes, comments)."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('views_long',__file__)
import numpy as np,pandas as pd
g=pd.read_csv('growth_curve.csv');day=np.arange(0,31.);rate=np.interp(day,g.a,g['mean']);gain=np.array([np.trapezoid(rate[int(i):],day[int(i):]) if i<30 else 0 for i in day])
d=pd.read_pickle('v_orig.pkl');f=np.exp(np.interp(d.age_days,day,gain))
for c in('views','likes','comments'):d[c]=d[c]*f
d.to_pickle('v.pkl')
