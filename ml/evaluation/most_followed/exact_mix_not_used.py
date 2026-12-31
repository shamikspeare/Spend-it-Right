"""Budget step: money + creators -> the plan with the most predicted views. No ML here; it uses the numbers of the other parts.
Views: Influencer Intel (through Trend Scout). Trust: Campaign Auditor. Prices: sim_price_ columns of creators_india.csv (SIMULATED).
Order: trust first, then the best mix of views for the money. Hype only sorts the chosen list. A growing topic never raises views or cancels a warning."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
import numpy as np,pandas as pd
from scipy.optimize import milp,LinearConstraint,Bounds
def best_mix(views,cost,budget,most=1,max_people=20,must=()):
    """Exact answer, not a rule of thumb: which creators give the most views within the budget. most: posts allowed per creator."""
    v=np.asarray(views,float);c=np.asarray(cost,float);n=len(v)
    if not n: return np.zeros(0,int)
    m=np.broadcast_to(np.asarray(most,float),n).copy();m[c*1>budget]=0;lo=np.zeros(2*n)
    for i in must: lo[n+i]=lo[i]=1;m[i]=max(m[i],1)
    # first n: posts, last n: chosen or not
    A=np.zeros((2+n,2*n));A[0,:n]=c;A[1,n:]=1;A[2:,:n]=np.eye(n);A[2:,n:]=-np.diag(np.maximum(m,1))
    r=milp(-np.r_[v/v.max(),np.zeros(n)],constraints=LinearConstraint(A,-np.inf,np.r_[budget,max_people,np.zeros(n)]),integrality=np.ones(2*n),bounds=Bounds(lo,np.r_[m,np.ones(n)]),options=dict(time_limit=5,mip_rel_gap=.001))
    if r.x is None: raise ValueError('The creators you insist on cost more than the budget')
    return np.round(r.x[:n]).astype(int)
