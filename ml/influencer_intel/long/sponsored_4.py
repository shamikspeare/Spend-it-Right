"""Video-level test on earlier dates: does knowing a video is sponsored help? base / +flag / +flag and creator's own past sponsored gap (shrunk to niche, known by D-7)."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('views_long',__file__)
import sys;from stack import *
DR=sys.argv[3];E,W=vload(DR);T=E.D.max();d=pd.read_pickle(DR+'/v.pkl');vi=W.vid.astype(int).values
t=d.t.values;pd_=d.paid_promotion.values.astype(bool);Y=np.log(d.views.values+1.);cr=d.creator_id.astype('category').cat.codes.values;ni=d.niche.astype('category').cat.codes.values
assert np.allclose(W.y.values,Y[vi])
base=pd.Series(Y).groupby(cr).transform(lambda s:s.shift(1).rolling(30,min_periods=8).median()).values;L=np.clip(Y-base,-2.5,2.5);ok=np.isfinite(L);nc,nn=cr.max()+1,ni.max()+1
c2n=np.zeros(nc,int);c2n[cr]=ni
def gap(D):
    m=ok&(t<D-7);mn=lambda k,q,n:(np.bincount(k[q],weights=L[q],minlength=n),np.bincount(k[q],minlength=n))
    sN,cN=mn(cr,m&~pd_,nc);sP,cP=mn(cr,m&pd_,nc);nrm=sN/np.maximum(cN,1);ex=L-nrm[cr];q=m&pd_;G=ex[q].mean()
    nx=(np.bincount(ni[q],weights=ex[q],minlength=nn)+100*G)/(np.bincount(ni[q],minlength=nn)+100);s=np.bincount(cr[q],weights=ex[q],minlength=nc);return (s+5*nx[c2n])/(cP+5),cP
W['v_paid']=pd_[vi].astype(float);W['v_pgap']=0.;W['v_pn']=0.;DD=E.D.values[W.row.values];cv=cr[vi]
for D in np.unique(DD):
    g,n=gap(D);m=DD==D;W.loc[m,'v_pgap']=g[cv[m]];W.loc[m,'v_pn']=n[cv[m]]
W['v_pexp']=W.v_paid*W.v_pgap
VF=['j']+[c for c in W if c[0]=='z' or (c.startswith('v_') and c not in('v_paid','v_pgap','v_pn','v_pexp'))];F0=SF+VF;out=[]
FP=F0+['v_paid','v_pexp','v_pn']
for k in map(int,sys.argv[1].split(',')):
    D=T-30*k;mk=lambda w:pd.concat([w.reset_index(drop=True),E.loc[w.row,SF+['creator_id','niche']].loc[:,lambda x:~x.columns.duplicated()].reset_index(drop=True)],axis=1)
    a=W[(W.tt.values<=D-30)&(W.j.values<8)];a=a.iloc[np.random.default_rng(0).choice(len(a),min(len(a),150000),replace=False)];A,B=mk(a),mk(W[(DD==D)&(W.j.values<5)])
    o=B[['creator_id','niche','j','vid','y','pub','logU','b','v_paid','v_pgap','v_pn']].copy();o['k']=k;ms=vfit(A,FP);o['flag+gap']=vpred(ms,B,FP)
    B0=B.assign(v_paid=0.,v_pexp=0.);B1=B.assign(v_paid=1.,v_pexp=B.v_pgap);o['p0']=vpred(ms,B0,FP);o['p1']=vpred(ms,B1,FP)
    if k==0:
        o['base']=vpred(vfit(A,F0),B,F0);os.makedirs(DR+'/paid_models',exist_ok=True);[m.save_model(f'{DR}/paid_models/video_paid_{q}.txt') for q,m in enumerate(ms)]
    out.append(o)
pd.concat(out).to_pickle(f'paid4_{sys.argv[2]}.pkl')
