"""Everything the three models knew on a past date, for all categories. usage: tables.py sep|oct"""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.use('evaluation/seven_tests/auditor_28oct')
paths.enter('planner_tests',__file__)
import sys;K=sys.argv[1];sys.path[:0]=[f"{paths.work('planner_tests')}ao",f"{paths.work('planner_tests')}final",f"{paths.work('planner_tests')}cost"]
import re,pickle,numpy as np,pandas as pd;from app.agents.trend_scout.category_tree import CATS;from app.agents.influencer_intel.video_model import *;import label;from app.pricing.price_model import price
W=f"{paths.work('planner_tests')}";NAMES=[c[1] for c in CATS];DAY={'sep':'2026-09-28','oct':'2026-10-28'}[K];AO=W+{'sep':'as/','oct':'ao/'}[K]
M=TM(W+K+'_level');D=M.D;d=M.d;c=pd.read_pickle(paths.config.VIDEO_TITLES);title=c.title.fillna('').str.lower();P=np.load(paths.config.VIDEO_CATEGORIES);cat=np.where(P.max(1)>.5,P.argmax(1),-1);rec=(M.t>D-730)&(M.t<D);cid=d.creator_id.values
lu=d[M.t<D-7].groupby('creator_id').logU.apply(lambda v:v.tail(10).median());info=pd.read_csv(paths.config.CREATORS).set_index('creator_id');sp=pd.read_csv(paths.config.SPONSORED_EFFECT).set_index('creator_id').expected_sponsored_effect_pct
def longs(cn,product=None):
    k=NAMES.index(cn);inc=(cat==k)&rec;pool=np.where(inc)[0]
    if product:
        w=np.where(title.str.contains(r'(?<!\w)'+re.escape(product)+r's?(?!\w)',regex=True).values&inc)[0]
        if len(w)>=20 and len(set(cid[w]))>=5:pool=w
    n=pd.Series(cid[inc]).value_counts();cs=[x for x in n[n>=5].index if x in M.rows.index];rg=np.random.default_rng(0);F=[];G=[]
    for x in cs:
        q=pool[cid[pool]!=x]
        if len(q)<3:continue
        q=np.sort(rg.choice(q,min(12,len(q)),replace=False));F.append(M.feats(x,np.asarray(M.X[q]),None,M.TP[q]));G+=[x]*len(q)
    if not F:return pd.DataFrame(columns=['id','views','n'])
    p=pd.Series(M.predict(F)).groupby(np.array(G)).mean();v=np.exp(p+lu.reindex(p.index))*(1+sp.reindex(p.index).fillna(sp.median())/100);return pd.DataFrame(dict(id=p.index,views=v.values,n=n[p.index].values))
if __name__=='__main__':
    L={n:longs(n) for n in NAMES}
    s=pd.read_pickle(W+'shorts_cat.pkl');past=s.upload_date_ist<DAY;sc=s[past&(s.cat>=0)&(s.upload_date_ist>=str(pd.Timestamp(DAY)-pd.Timedelta(days=730))[:10])].groupby(['cat','creator_id']).size();SF=pd.read_csv(W+f'shorts_{K}.csv').set_index('creator_id');SF=SF[SF.up90>=1]
    H={}
    for k,n in enumerate(NAMES):
        z=sc.loc[k] if k in sc.index.get_level_values(0) else pd.Series(dtype=int);z=z[z>=5];z=z[z.index.isin(SF.index)];H[n]=pd.DataFrame(dict(id=z.index,views=SF.views.reindex(z.index).values,n=z.values))
    fs=info.fame_score.where(info.fame_score.notna(),None)
    PL={i:price(info.niche[i],float(np.exp(M.rows.med10[i])),None,'segment',tier=info.tier[i],fame_score=fs[i]) for i in M.rows.index if i in info.index}
    PS={i:price(info.niche[i],None,float(SF.med10[i]),'youtube_short',tier=info.tier[i],fame_score=fs[i]) for i in SF.index if i in info.index}
    x=s[(s.upload_date_ist<str(pd.Timestamp(DAY)-pd.Timedelta(days=6))[:10])&(s.views>=100)&s.likes.notna()].sort_values('upload_date_ist').groupby('creator_id').tail(20);x=x.assign(r=np.log((x.likes+x.comments.fillna(0)+.5)/x.views));g=x.groupby('creator_id').r;ni=info.niche.reindex(g.size().index);m=g.median();b=m.groupby(ni).transform('median');RS=100*np.exp(b+(m-b)*g.size()/(g.size()+5))
    RL=pd.read_csv(W+f'eng_{K}.csv').set_index('creator_id').engagement_rate
    a=pd.read_csv(AO+'number_checks.csv').set_index('creator_id');a['reasons']=a.reasons.fillna('');a=a.join(pd.read_csv(AO+'detector.csv').set_index('creator_id'))
    for q in('daily_z','since2025_z','sub_growth_z','negative_rank','ad_mood_change'):a[q]=np.nan
    a['copied']=False;a['audience']='unknown';a['subs_per_life_view']=0.;aud={i:label.audit(r,today=DAY) for i,r in a.iterrows()}
    mo=pd.read_csv(W+f'mood_{K}.csv').set_index('creator_id');cold=set(mo.index[(mo.mood_rank<=.10)&(mo.bad_videos_share>=.5)]);print('cold audiences',len(cold),'labels',pd.Series([v['label'] for v in aud.values()]).value_counts().to_dict())
    def real(d,ids,v,e):
        f=pd.DataFrame(dict(c=ids,v=v,e=e)).groupby('c').head(5);g=f.groupby('c');return g.agg(v=('v','mean'),e=('e','mean'),n=('v','size')).query('n>=3')
    q=np.where((M.t>=D)&(d.age_days.values>=30))[0];ou=real(d,cid[q],d.pub_views.values[q],(d.likes.fillna(0)+d.comments.fillna(0)).values[q])
    q=s[(s.upload_date_ist>=DAY)&(s.age_days>=30)].sort_values('upload_date_ist');os_=real(s,q.creator_id.values,q.views.values,(q.likes.fillna(0)+q.comments.fillna(0)).values)
    T=pd.read_csv(W+f'trend_{K}.csv').set_index('topic').label.replace('too few videos','unknown').to_dict()
    pickle.dump(dict(day=DAY,long=L,short=H,price_long=PL,price_short=PS,rate_long=RL,rate_short=RS,audit=aud,cold=cold,real_long=ou,real_short=os_,trend=T,subs=info.subscribers,tier=info.tier,niche=info.niche),open(W+f'tab_{K}.pkl','wb'));print(K,'long pairs',sum(map(len,L.values())),'shorts pairs',sum(map(len,H.values())),'rates',RL.median(),RS.median())
