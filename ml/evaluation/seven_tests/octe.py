import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('planner_tests',__file__)
import sys
s=open(paths.use('influencer_intel/long')+'build2.py').read()
def r(a,b):
    global s;assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
r('DS=[TEST-30*k for k in range(52)]','DS=[TEST]');r('or n>=len(ix) ','');r(' or T[n]>D+WIN or AG[ix[n]]<30','')
r('dif=np.diff(y);r0=np.clip(np.median(np.abs(dif))**2*1.1,.04,2.5) if len(y)>5 else .5','dif=np.diff(y[T<DS[0]-SET]);r0=np.clip(np.median(np.abs(dif))**2*1.1,.04,2.5) if len(dif)>4 else .5')
i=s.index("        hh=h[-150:]");j=s.index("        R.append(r)");s=s[:i]+s[j:]
s=s[:s.index("E.to_pickle(dr+'/e.pkl')")]+"E.to_pickle(dr+'/e.pkl');print(E.shape,D)\n"
exec(compile(s,'oct','exec'))
