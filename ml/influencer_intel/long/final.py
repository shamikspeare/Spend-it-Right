"""usage: final.py DIR. Scores the planning date once. Setup fixed beforehand on earlier dates: next 1 = two-stage; next 5, 10, 15 = 2 parts two-stage + 1 part neural net."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('views_long',__file__)
import sys,json,pickle;from stack import *
dr=sys.argv[1];E,W=vload(dr);T=E.D.max();SIG=.207;st={};os.makedirs(dr+'/models',exist_ok=True)
for k in(0,3,5,7):st[k]=video_stage(E,W,T-30*k)
for i,m in enumerate(st[0][2]):m.save_model(f'{dr}/models/video_{i}.txt')
def point(tr,te,F,y,N):
    s=np.mean([lg(tr,te,F,y,'b',seed=i)[0] for i in(0,1,2)],0)
    return s if N==1 else (2*s+others(tr,te,F,y,'b',('mlp',))['mlp'])/3
def q(tr,te,F,y,b='b'):return [np.mean([lg(tr,te,F,y,b,'quantile',seed=i,alpha=a)[0] for i in(0,1)],0) for a in(.1,.9)]
def ci(a,b):
    r=np.random.default_rng(0);i=r.integers(0,len(a),(4000,len(a)));return np.quantile(1-a[i].mean(1)/b[i].mean(1),[.025,.975]).round(3).tolist()
pc=lambda f,t:float(np.median(np.abs(np.exp(f-t)-1)));res={};out=[]
for tgt in('views','engagement'):
    for N in(1,5,10,15):
        y=f'N{N}_y' if tgt=='views' else f'N{N}_eng';b='b' if tgt=='views' else 'b_eng';F=feats(N)+(GF if tgt=='views' else ENG)
        def data(k):
            tr,te=split(E,N,T-30*k,'y' if tgt=='views' else 'eng')
            if tgt=='views':tr,te=add(tr,agg(E,st[k][0],N)),add(te,agg(E,st[k][1],N))
            return tr,te
        sc=[]
        for k in(3,5,7):
            tr,c=data(k);lo,hi=q(tr,c,F,y,b);sc.append(np.maximum(lo-c[y].values,c[y].values-hi))
        t=np.quantile(np.concatenate(sc),.8);tr,te=data(0)
        p=point(tr,te,F,y,N) if tgt=='views' else np.mean([lg(tr,te,F,y,b,seed=i)[0] for i in range(4)],0);lo,hi=q(tr,te,F,y,b);x=1.28*SIG;U=te[f'N{N}_logUplan'].values*(1 if tgt=='views' else -1)
        L,H=p-np.sqrt(np.maximum(p-lo+t,0)**2+x*x)+U,p+np.sqrt(np.maximum(hi+t-p,0)**2+x*x)+U;f=p+U;z=te[f'N{N}_pub' if tgt=='views' else f'N{N}_engpub'].values;r=te.pub_avg10.values if tgt=='views' else te.pub_eng10.values
        e,e0=np.abs(z-f),np.abs(z-r);cov=(z>=L)&(z<=H)
        o=dict(n=len(te),n_train=len(tr),model=e.mean(),recent=e0.mean(),better=1-e.mean()/e0.mean(),ci=ci(e,e0),miss=pc(f,z),miss_recent=pc(r,z),x2=(e<np.log(2)).mean(),x2_recent=(e0<np.log(2)).mean(),bias=(z-f).mean(),cover=cov.mean(),width=float(np.exp(np.median(H-L))))
        if tgt=='views':e1=np.abs(z-te.pub_med10.values);o.update(median10=e1.mean(),miss_median10=pc(te.pub_med10.values,z))
        res[f'{tgt}_{N}']={a:(round(float(v),4) if not isinstance(v,list) else v) for a,v in o.items()};print(tgt,N,res[f'{tgt}_{N}'],flush=True)
        out.append(pd.DataFrame(dict(creator_id=te.creator_id.values,niche=te.niche.astype(str).values,target=tgt,next_videos=N,actual=np.exp(z),predicted=np.exp(f),low=np.exp(L),high=np.exp(H),recent_average10=np.exp(r),recent_median10=np.exp(te.pub_med10.values))))
json.dump(res,open(dr+'/results.json','w'),indent=1);pd.concat(out).to_csv(dr+'/predictions.csv',index=False,float_format='%.5g')
