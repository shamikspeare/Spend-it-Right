import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('planner_tests',__file__)
from ev import *
T=pickle.load(open('tab_oct.pkl','rb'));eng=pd.read_csv('eng_oct.csv').set_index('creator_id').engagement_score;R=[]
base=dict(joint.S);V={'new':{},'repeat .85':dict(repeat=.85),'repeat .7':dict(repeat=.7),'one post':dict(max_posts=1),'share .25':dict(max_share=.25),'no related':dict(rel=False),'no trust':dict(tr=1.),'no mood':dict(mo=1.)}
for cat in T['long']:
    for fm,Bs in((('segment',),(5e5,1e6)),(('youtube_short',),(3e5,)),(('segment','youtube_short'),(1e6,))):
        C=cands(T,cat,fm)
        if sum(c['main'] for c in C)<10:continue
        for B in Bs:
            for g in('views','balanced','engagement'):
                fa=score(famous(C,B),T);o=score(old(C,B,g,T,cat,eng),T);rows={'famous':fa,'old':o}
                for n,s in V.items():
                    s=dict(s);rel=s.pop('rel',True);tr=s.pop('tr',.7);mo=s.pop('mo',.9);joint.TRUST['check first']=tr;joint.MOOD=mo;P=joint.plan(C,B,g,T['trend'].get(cat,'unknown'),rel,s={**base,**s})['picks'];joint.TRUST['check first']=.7;joint.MOOD=.9;rows[n]=score(P,T)
                for n,x in rows.items():R.append(dict(cat=cat,fm='+'.join(fm),B=B,goal=g,plan=n,**x))
R=pd.DataFrame(R);R.to_pickle('oct_all.pkl');K=['cat','fm','B','goal'];f=R[R.plan=='famous'].set_index(K);o=R[R.plan=='old'].set_index(K)
for m in('views','eng','trusted_views'):
    z=R[R.plan!='famous'].set_index(K+['plan'])[m].unstack();a=np.log(z.div(f[m],axis=0));b=np.log(z.div(o[m],axis=0))
    print('\n',m,'geometric mean vs famous');print(np.exp(a.groupby(['fm','goal']).mean()).round(2).T.to_string());print('wins',(a>0).groupby(['fm','goal']).mean().round(2)[['old','new']].T.to_string());print('vs old');print(np.exp(b.groupby(['fm','goal']).mean()).round(2).T.to_string())
print(R.groupby('plan')[['flagged_rs','spent','creators','related_rs']].mean().round(0))
