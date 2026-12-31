"""Campaign Auditor: what changed between two readings. New views should bring some new likes, and new subscribers should come with views.
Uses our daily readings (all days found) and the 2025 readings in SponsorBlock YouTube Metadata (CC BY 4.0). Output: growth.csv"""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('campaign_auditor',__file__)
import pandas as pd,numpy as np,json,gzip,glob,requests,os
D=f'{paths.CREATOR_LISTS}';S=paths.work('collect');C=paths.work('campaign_auditor');OUT=f'{paths.AUDITOR}'
c=pd.read_csv(D+'creators_india.csv');c=c[c.meets_minimum=='yes'].set_index('channel_id')
def rd(p):
    o=[]
    for l in gzip.open(p,'rt'):
        try: j=json.loads(l);s=j['statistics'];o.append((j['id'],j['snippet']['channelId'],int(s['viewCount']),int(s['likeCount']),int(s.get('commentCount',0))))
        except Exception: pass
    return pd.DataFrame(o,columns=['id','ch','v','l','c']).drop_duplicates('id').set_index('id')
def compare(a,b,least):
    m=a.join(b[['v','l']],rsuffix='2',how='inner');m['dv'],m['dl']=m.v2-m.v,(m.l2-m.l).clip(lower=0);m=m[(m.dv>=least)&(m.l>20)];m['e']=m.dv*m.l/m.v
    g=m.groupby('ch').agg(videos=('dv','size'),dv=('dv','sum'),dl=('dl','sum'),e=('e','sum'));g['x']=np.log((g.dl+1)/(g.e+1));g=g[(g.videos>=3)&(g.e>=30)]
    x=g.x-g.x.median();return g.assign(z=x/np.sqrt((1.4826*x.abs().median())**2+1/g.e))
R=sorted(glob.glob(S+'readings/reading_*.jsonl.gz'));first=rd(S+'long_reading_2026-12-27.jsonl.gz');d=compare(first,rd(R[-1]),300);print('daily: creators',len(d),'views without likes',(d.z<-3.5).sum(),'likes without views',(d.z>3.5).sum())
f=C+'sb2025.pkl'
if not os.path.exists(f):
    v=pd.concat([pd.read_parquet(p,columns=['id','channel_id','view_count','like_count','comment_count','channel_follower_count','timestamp']) for p in sorted(glob.glob(f"{paths.work('external')}vm/*.parquet"))]);v=v[v.channel_id.isin(c.index)].drop_duplicates('id');n={}
    for i in range(0,len(v),50):
        for x in requests.get('https://www.googleapis.com/youtube/v3/videos',params=paths.with_key(dict(part='statistics',id=','.join(v.id[i:i+50]),maxResults=50)),timeout=30).json().get('items',[]): n[x['id']]=(int(x['statistics'].get('viewCount',0)),int(x['statistics'].get('likeCount',0)))
    v['v2']=v.id.map(lambda i:n.get(i,(np.nan,))[0]);v['l2']=v.id.map(lambda i:n.get(i,(0,np.nan))[1]);v.to_pickle(f)
v=pd.read_pickle(f);a=v.dropna(subset=['view_count','like_count','v2','l2']);a=pd.DataFrame(dict(ch=a.channel_id.values,v=a.view_count.values,l=a.like_count.values,v2=a.v2.values,l2=a.l2.values),index=a.id)
print('2025 to now: videos',len(a),'lost views',(a.v2<a.v*.98).sum());y=compare(a[['ch','v','l']],a[['ch','v2','l2']].rename(columns=dict(v2='v',l2='l')),2000);print('creators',len(y),(y.z<-3.5).sum(),(y.z>3.5).sum())
s=v.groupby('channel_id').channel_follower_count.median();w=pd.read_csv(paths.RAW+'indian_videos_5y.csv',usecols=['creator_id','upload_date_ist','views']);w=w[w.upload_date_ist>='2025-10-01'].groupby('creator_id').views.sum()
g=pd.DataFrame(dict(s0=s)).join(c[['creator_id','subscribers','niche']],how='inner');g['views']=g.creator_id.map(w).fillna(0);g['up']=g.subscribers-g.s0;g['rel']=g.subscribers/g.s0
b=g[(g.up>5000)&(g.rel>1.1)];x=np.log(b.up/(b.views+1000));x=x-x.median();b=b.assign(z=x/(1.4826*x.abs().median()));print('subscriber growth: creators',len(g),'grew 10%+',len(b),'without views',(b.z>3).sum());print(b.sort_values('z').tail(4)[['s0','subscribers','views','z']])
lost=a[a.v2<a.v*.98].groupby('ch').size()
o=pd.DataFrame(index=c.index).join(d[['z','videos']].rename(columns=dict(z='daily_z',videos='daily_videos'))).join(y.z.rename('since2025_z')).join(b.z.rename('sub_growth_z'));o['lost_views_videos']=lost;o.insert(0,'creator_id',c.creator_id);o.round(2).to_csv(OUT+'growth.csv',index=False)
