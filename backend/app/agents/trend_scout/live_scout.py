"""Any product word -> its category and trend -> creators with predicted views on that product.
The category list is fixed. A language model may propose categories, but only names on the list pass, and the meaning model must agree (top 3); otherwise the manager is asked."""
import re,time,json,numpy as np,pandas as pd
from app import config
from app.agents.influencer_intel.video_model import TM
from .category_tree import CATS
NAMES=[c[1] for c in CATS];LOW={n.lower():n for n in NAMES}
class Scout:
    def __init__(s):
        s.M=M=TM(config.VIEWS_NOW,blur=False);c=pd.read_pickle(config.VIDEO_TITLES);assert (c.creator_id.values==M.d.creator_id.values).all()
        s.title=c.title.fillna('').str.lower();P=np.load(config.VIDEO_CATEGORIES);s.cat=np.where(P.max(1)>.5,P.argmax(1),-1);s.rec=M.t>M.D-730;s.cid=c.creator_id.values
        s.TR=pd.read_csv(config.CATEGORY_TRENDS).set_index('topic');s.lu=M.d.groupby('creator_id').logU.apply(lambda v:v.tail(10).median())
        s.info=pd.read_csv(config.CREATORS).set_index('creator_id');s.sp=pd.read_csv(config.SPONSORED_EFFECT).set_index('creator_id').expected_sponsored_effect_pct;s.cal=json.load(open(config.VIEWS_RANGE))
    def category(s,product,proposed=None):
        """returns (category or None, choices to show the manager)"""
        from . import category_lookup as lookup  # loaded only when needed, because it brings in torch
        q=lookup.look([product])[0];o=q.argsort()[::-1];top=[NAMES[i] for i in o[:3]]
        if proposed is not None:
            n=LOW.get(str(proposed).strip().lower());return (n,[]) if n in top else (None,([n] if n else [])+top)
        return (top[0],top[1:]) if q[o[0]]-q[o[1]]>.03 else (None,top)
    def run(s,product,cat,top=5):
        M=s.M;k=NAMES.index(cat);inc=(s.cat==k)&s.rec;word=s.title.str.contains(r'(?<!\w)'+re.escape(product.lower())+r's?(?!\w)',regex=True).values&s.rec
        pool=np.where(word&inc)[0];basis='word' if len(pool)>=20 and len(set(s.cid[pool]))>=5 else 'category';pool=pool if basis=='word' else np.where(inc)[0]
        n=pd.Series(s.cid[inc]).value_counts();cs=[c for c in n[n>=5].index if c in M.rows.index];rg=np.random.default_rng(0);F=[]
        for c in cs:
            q=pool[s.cid[pool]!=c];q=np.sort(rg.choice(q,min(12,len(q)),replace=False));F.append(M.feats(c,np.asarray(M.X[q]),None,M.TP[q]))
        f=np.concatenate(F and [M.predict(F)]);w=np.concatenate([[c]*len(x) for c,x in zip(cs,F)]);p=pd.Series(f).groupby(w).mean().reindex(cs)
        R=M.rows.loc[cs];b=np.digitize(R.sd30.values,s.cal['edges']);y=p.values+s.lu.reindex(cs).values;sf=s.sp.reindex(cs).fillna(s.sp.median()).values
        own=pd.Series(s.cid[word]).value_counts().reindex(cs).fillna(0).astype(int).values
        r=pd.DataFrame(dict(creator_id=cs,tier=s.info.tier.reindex(cs).values,videos_in_category=n[cs].values,videos_on_product=own,views=np.exp(y),low=np.exp(y+np.array(s.cal['lo'])[b]),high=np.exp(y+np.array(s.cal['hi'])[b]),usual_views=np.exp(R.pub_med10.values),sponsored_views=np.exp(y)*(1+sf/100))).sort_values('sponsored_views',ascending=False)
        for c in('views','low','high','usual_views','sponsored_views'):r[c]=r[c].map(lambda v:int(float('%.3g'%v)))
        t=s.TR.loc[cat];return dict(product=product,sector=CATS[k][0],category=cat,trend=t.label,change_pct=int(t.forecast_change_pct),stand_ins=basis,stand_in_videos=len(pool),creators=len(r),table=r if top is None else r.head(top))
if __name__=='__main__':
    S=Scout()
    for p,llm in[('sunscreen',None),('moisturizer','Skincare'),('dishwasher',None),('tv','TV and home appliances'),('dog food',None),('ghee','Everyday cooking and recipes'),('ghee','Dairy'),('ghee',None)]:
        t=time.time();c,ch=S.category(p,llm);print('\n##',p,'| proposed:',llm,'->',c,'' if c else f'ASK MANAGER: {ch}')
        if c:r=S.run(p,c,3);print({k:v for k,v in r.items() if k!='table'},round(time.time()-t,1),'s');print(r['table'].to_string(index=False))
