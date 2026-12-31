import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('pricing',__file__)
import sys,json;sys.path.insert(0,f'{paths.HERE}/pricing')
from prices import *
NI=[n for n in F if n[0]!='~'];al=lambda ns,v:{n:v for n in ns}
EST='Estimate';PUBL='Published'
Bf,Ed,En,Fi,Fo,Ga,He,Li,Te,Tr=sorted(NI)
D=[.15,.25,.40];G=[.30,.40,.60]
SE={'Normal weeks':{},'Diwali':{**al(NI,D),Ga:G},'Navratri and Durga Puja':al((Bf,Fo,Li),[.05,.15,.20]),'Raksha Bandhan':al((Bf,Fo,Li),[.05,.10,.15]),'Holi':al((Bf,Fo,Li),[.05,.10,.15]),'Eid, Onam, Ganesh Chaturthi, Pongal':al((Bf,Fo,Li),[0,.05,.15]),
'Christmas':al((Bf,Fo,Li,Tr),[.05,.10,.20]),'New Year':{**al((He,Tr,Fi),[.05,.10,.20]),Ga:G},"Valentine's Day":al((Bf,Li),[0,.10,.15]),'Wedding season':al((Bf,Li),[.05,.10,.15]),'IPL':{**al(NI,[0,.05,.10]),Ga:G},
'Republic Day sales':al((Te,Bf,Li),[0,.05,.10]),'Independence Day sales':al((Te,Bf,Li),[0,.05,.10]),'Tax season':al((Fi,),[0,0,.10]),'Exam and admission season':al((Ed,),[0,0,.10])}
MO={'Normal weeks':'Rest of the year','Diwali':'Oct-Nov','Navratri and Durga Puja':'Sep-Oct','Raksha Bandhan':'Aug','Holi':'Mar','Eid, Onam, Ganesh Chaturthi, Pongal':'Varies','Christmas':'Dec','New Year':'Dec-Jan',"Valentine's Day":'Feb','Wedding season':'Nov-Feb, Apr-Jun','IPL':'Mar-May','Republic Day sales':'Jan','Independence Day sales':'Aug','Tax season':'Jan-Mar','Exam and admission season':'Jan-Jul'}
def ev(s,n):return 'Default' if s=='Normal weeks' else 'Published' if s=='Diwali' or (n==Ga and s in('IPL','New Year')) else 'Estimate' if n in SE[s] else 'No extra assumed'
VT={'short_mention':[.5,.7,.8],'segment':[1,1,1],'full_video':[1.33,2,2],'youtube_short':[1,1,1]};VL={'short_mention':'Short mention','segment':'Segment','full_video':'Full video','youtube_short':'YouTube Short'}
json.dump(dict(note='SIMULATED prices from published guides; no real quotes',rupees_per_view=dict(long=[LOW,MID,HIGH],youtube_short=[.20,.30,.40]),smallest_fee=dict(long=FLOOR,youtube_short=5000),niche_factor={n:round(F[n],3) for n in NI},size_factor=[[20000,37/22],[87000,1],[275000,16/22],[850000,14/22]],video_types=VT,seasons=SE,extras={'No rival brands for 30 days':[.25,.40,.60],'No rival brands for 90 days':[.20,.80,1.50],'Using the video in your own ads, 30 days':[.20,.35,.50],'Rush delivery':[.15,.25,.35],'Agency or manager fee':[.15,.20,.25]},fame=dict(tiers=['S+'],extra=[.10,.50],subscribers=[5e6,5e7],instagram=[1e6,5e7],instagram_points=20),instagram_addon=dict(tiers=['S+','S','A'],view_share=[.05,.10,.15],rupees_per_view=[.20,.40,.60],smallest_fee=2500)),open('price_settings.json','w'),indent=1)
from app.pricing.price_model import price,fame_score,fame_extra,instagram_price
c=pd.read_pickle(f"{paths.work('pricing')}c.pkl")[['creator_id','niche','tier','subscribers','usual_views_old_counting']]
s=pd.read_pickle(f"{paths.work('views_shorts')}v.pkl");s=s[s.age_days>=30].sort_values(['creator_id','t']);g=s.groupby('creator_id').tail(10).groupby('creator_id').views.agg(['median','size']);c=c.merge(g[g['size']>=10]['median'].rename('usual_shorts_views'),on='creator_id',how='left')
ig=pd.read_csv(P+'creators_india.csv').set_index('creator_id');f=ig.instagram_followers.where(ig.instagram_match=='ok');c['instagram_followers']=c.creator_id.map(f)
top=c.tier=='S+';c['fame_tag']=np.where(top,'Famous','');c['fame_score']=pd.array([fame_score(a,i) if z else None for a,i,z in zip(c.subscribers,c.instagram_followers,top)],dtype='Int64')
c['fame_extra']=[fame_extra(t,None if pd.isna(x) else x)[1] for t,x in zip(c.tier,c.fame_score)]
for v in VT:
    P_=[price(n,l,h,v,tier=t,fame_score=None if pd.isna(x) else x) for n,l,h,t,x in zip(c.niche,c.usual_views_old_counting,c.usual_shorts_views,c.tier,c.fame_score)]
    for b in('low','usual','high'):c[f'{v}_{b}']=pd.array([p[b] if p else None for p in P_],dtype='Int64')
I_=[instagram_price(n,i,t) for n,i,t in zip(c.niche,c.instagram_followers,c.tier)]
for b in('low','usual','high'):c[f'instagram_reel_{b}']=pd.array([p[b] if p else None for p in I_],dtype='Int64')
c.loc[~c.tier.isin(['S+','S','A']),'instagram_followers']=np.nan
c=c.sort_values('subscribers',ascending=False).reset_index(drop=True);c.to_csv('creator_prices.csv',index=False)
o2=pd.read_csv(f"{paths.work('pricing/v2')}creator_prices.csv").set_index('creator_id').loc[c.creator_id];k=(c.tier!='S+').values;print('non S+ unchanged:',all((c.loc[k,v].astype(float).fillna(-1).values==o2[v][k].astype(float).fillna(-1).values).all() for v in ['short_mention_low','segment_usual','full_video_high','youtube_short_usual']));q=c[~k];print('S+',len(q),'score',q.fame_score.astype(float).describe(percentiles=[.1,.5,.9]).round().to_dict(),'extra',q.fame_extra.quantile([0,.1,.5,.9,1]).round(2).tolist(),'with IG in score',q.instagram_followers.notna().sum());print(c[c.instagram_reel_usual.notna()].groupby('tier').instagram_reel_usual.describe().round().to_string());z=c[c.instagram_reel_usual.notna()];print('reel/segment',(z.instagram_reel_usual.astype(float)/z.segment_usual.astype(float)).median());print(q.nlargest(5,'fame_score')[['subscribers','instagram_followers','fame_score','fame_extra','segment_usual','instagram_reel_usual']].to_string())
T=['All sizes','C','B','A','S','S+'];TN={'All sizes':'60K+','C':'60K-1L','B':'1L-5L','A':'5L-10L','S':'10L-50L','S+':'50L+'};R=[]
for n in sorted(NI):
    for t in T:
        q=c[(c.niche==n)&((c.tier==t)|(t=='All sizes'))]
        for v in VT:
            u=q[v+'_usual'].dropna().astype(float)
            if len(u)==0:continue
            a=u.quantile([.25,.5,.75]).values
            for z in SE:
                e=SE[z].get(n,[0,0,0]);R.append((n,t,TN[t],VL[v],z,MO[z],len(u),*[int(rnd(x*(1+e[1]))) for x in a],e[1],e[0],e[2],ev(z,n)))
R=pd.DataFrame(R,columns='niche channel_size subscribers video_type season months creators price_from price_typical price_to season_extra season_extra_low season_extra_high season_evidence'.split());R['few_creators']=np.where(R.creators<8,'yes','');R.to_csv('niche_season_prices.csv',index=False);R.to_pickle('R.pkl')
b=pd.read_csv(f"{paths.work('pricing/v1')}subtopic_prices.csv");FX=c.set_index('creator_id').fame_extra;UV=c.set_index('creator_id').usual_views_old_counting
# Shorts prices per subtopic: same creators as before
CATP=np.load(f'{paths.config.VIDEO_CATEGORIES}',mmap_mode='r').argmax(1);v=pd.read_csv(paths.RAW+'indian_videos_5y.csv',usecols=['creator_id','age_days']);v['cat']=CATP;v=v[v.age_days<=365];sh=pd.crosstab(v.creator_id,v.cat,normalize='index').reindex(columns=range(49),fill_value=0);H=c.set_index('creator_id').usual_shorts_views;o=[]
for i in range(49):
    ids=[k for k in sh.index[sh[i]>=.2] if k in UV.index];w=UV[ids];w=np.maximum(w*MID*b.price_factor[i]*size(w),FLOOR)*(1+FX[ids])
    for ff,mm in(('mention',.7),('segment',1),('full_video',2)):
        for zz,qq in zip(('from','typical','to'),w.quantile([.25,.5,.75]) if len(w) else [np.nan]*3):b.loc[i,f'{ff}_{zz}']=int(rnd(qq*mm))
    x=H.reindex(ids).dropna();p=np.maximum(x*.3*b.price_factor[i]*size(x),5000)*(1+FX[x.index]);o.append([len(x)]+([int(rnd(q)) for q in p.quantile([.25,.5,.75])] if len(x) else [None]*3))
b[['short_creators','youtube_short_from','youtube_short_typical','youtube_short_to']]=o;b.to_csv('subtopic_prices.csv',index=False)
N=R[(R.season=='Normal weeks')];print(len(R));print(N[N.channel_size=='All sizes'].pivot(index='niche',columns='video_type',values=['price_from','price_typical','price_to']).swaplevel(axis=1).sort_index(axis=1).to_string());print(N[(N.niche=='Tech')][['channel_size','video_type','creators','price_from','price_typical','price_to']].to_string())
print(price('Tech',500000,video='full_video',season='Diwali'),price('Tech',1e6,video='full_video'),price('Gaming',shorts_views=1e6,video='youtube_short',season='IPL',extras=['Rush delivery']));print(c.usual_shorts_views.notna().sum())
