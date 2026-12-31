import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import pandas as pd
z=pd.read_pickle('z2.pkl')
IL={'hi','ta','te','ml','bn','mr','kn','or','pa','gu','bho','as'}
z['indian']=(z.country=='IN')|(z.country.isna()&z.lang.isin(IL-{'bn'}))
z['lg']=z.lang.map(lambda x:'hi' if x in('hi','bho') else 'regional' if x in IL else 'en/other')
g=z[(z.p>=.4)&~z.org]
print(pd.crosstab(g.niche,[g.indian,g.lg]))
