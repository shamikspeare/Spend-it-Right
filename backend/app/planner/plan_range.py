"""Low-to-high range for a whole plan. Each creator's miss is drawn from their own 80% range; RHO is the part of a miss that all creators share (a slow week, a change in how views are counted).
Two posts by one creator miss together. CAP stops a few creators with very wide ranges from stretching the top of the total.
Set and checked on rebuilt plans for 28 Sep and 28 Oct 2026 (ml/evaluation/plan_range.py): the range held 82% and 80% for long videos, 90% and 80% for Shorts."""
import numpy as np
RHO=.1;CAP={'youtube_short':np.inf};LONG_CAP=1.;Z=1.2816
def total(P,draws=20000,seed=0):
    """P: picks with views (all posts), posts, low and high (one post), format. Returns low and high for the sum."""
    if not P:return 0.,0.
    v=np.array([p['views'] for p in P],float);one=v/[p['posts'] for p in P];lo=np.array([p['low'] for p in P],float);hi=np.array([p['high'] for p in P],float);cap=np.array([CAP.get(p['format'],LONG_CAP) for p in P])
    r=np.random.default_rng(seed);z=r.normal(size=(draws,1))*RHO**.5+r.normal(size=(draws,len(P)))*(1-RHO)**.5
    a=np.log(np.maximum(one/lo,1))/Z;b=np.minimum(np.log(np.maximum(hi/one,1))/Z,cap);t=(v*np.exp(np.where(z<0,z*a,z*b))).sum(1);return tuple(float(x) for x in np.quantile(t,[.1,.9]))
