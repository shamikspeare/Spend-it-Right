import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
# add picked creators (json list of dict cid,niche,source) + count columns to creators_india.csv
from gap import *
import sys,time
DATE='2026-12-27'
def save(new,S):
    F=D+'creators_india.csv';b=open(F,'rb').read();R=list(csv.DictReader(b.decode().splitlines(True)));h=list(R[0])
    for c in('long_videos_2y','meets_minimum'):
        if c not in h:h.insert(h.index('min_long_videos_2y')+1+(c=='meets_minimum'),c)
    allid=[int(x['creator_id'][1:]) for f in('creators.csv','creators_india.csv') for x in csv.DictReader(open(D+f))];k=max(allid)+1
    have={x['channel_id'] for x in R}
    for c,nic,src,lang in new:
        if c in have:continue
        have.add(c);j=S[c];s=int(j['statistics']['subscriberCount']);t=tier(s)
        R.append(dict(creator_id=f'C{k}',channel_id=c,channel_url='https://www.youtube.com/channel/'+c,niche=nic,second_niche='',confidence='high',labelled_by='checked by hand',subscribers=s,tier=t,min_long_videos_2y=M[t],subscribers_date=DATE,total_videos=j['statistics'].get('videoCount',''),total_channel_views=j['statistics'].get('viewCount',''),country='IN' if j['snippet'].get('country')=='IN' else '',language=lang or '',old_crm_label='',is_indian='True',source='youtube_search' if 'search' in src else src));k+=1
    for x in R:
        m=n(x['channel_id']);x['long_videos_2y']=min(m,100);x['meets_minimum']='yes' if m>=int(x['min_long_videos_2y']) else 'no'
    with open(F,'w',encoding='utf-8',newline='') as o:
        w=csv.DictWriter(o,h,extrasaction='ignore',lineterminator='\r\n' if b'\r\n' in b else '\n');w.writeheader();w.writerows(R)
    time.sleep(10);z=pd.read_csv(F,keep_default_na=False);assert z.channel_id.is_unique and z.creator_id.is_unique and (z.subscribers>=60000).all()
    ok=z[z.meets_minimum=='yes'];p=pd.crosstab(ok.niche,ok.tier).reindex(columns=list(TG),fill_value=0);g=(pd.Series(TG)-p).clip(lower=0)[list(TG)]
    print(len(z),'ok',len(ok));print(p);print('GAPS',int(g.values.sum()));print(g);print('usable to quota',int(p.clip(upper=pd.Series(TG),axis=1).values.sum()));print(z[z.meets_minimum=='no'].tier.value_counts().to_dict(),'zero',(z.long_videos_2y==0).sum());print(p.sum(axis=1).to_dict())
