import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
# usage: build.py long.jsonl out.csv
import json,sys,re,pandas as pd,numpy as np
r=pd.read_csv(f'{paths.CREATOR_LISTS}creators_india.csv')
from collect5y import sec
CAT={'1':'Film & Animation','2':'Autos & Vehicles','10':'Music','15':'Pets & Animals','17':'Sports','19':'Travel & Events','20':'Gaming','22':'People & Blogs','23':'Comedy','24':'Entertainment','25':'News & Politics','26':'Howto & Style','27':'Education','28':'Science & Technology','29':'Nonprofits & Activism'}
R=[]
for l in open(sys.argv[1]):
    i=json.loads(l);s=i['snippet'];t=i.get('statistics',{});c=i['contentDetails'];num=lambda k:int(t[k]) if k in t else None
    R.append((i['id'],s['channelId'],s['publishedAt'],s['title'],sec(c.get('duration')),num('viewCount'),num('likeCount'),num('commentCount'),CAT.get(s.get('categoryId'),s.get('categoryId')),s.get('defaultAudioLanguage',''),'|'.join(s.get('tags',[])),s.get('description_length',0),c.get('caption')=='true',i.get('paidProductPlacementDetails',{}).get('hasPaidProductPlacement'),i['t'],s.get('liveBroadcastContent','none'),'liveStreamingDetails' in i))
d=pd.DataFrame(R,columns='video_id channel_id uploaded_at title duration_sec views likes comments category audio_language tags description_length has_captions paid_promotion collected_at live x'.split()).drop_duplicates('video_id')
d=d[d.live=='none'].drop(columns=['live','x'])
d=d.merge(r[['channel_id','creator_id','niche','tier']],on='channel_id')
u=pd.to_datetime(d.uploaded_at,utc=True);col=pd.to_datetime(d.collected_at,utc=True);d['age_days']=((col-u).dt.total_seconds()/86400).round(2)
ist=u.dt.tz_convert('Asia/Kolkata');d['upload_date_ist']=ist.dt.strftime('%Y-%m-%d');d['upload_hour_ist']=ist.dt.hour;d['upload_weekday']=ist.dt.day_name()
d['like_rate']=(d.likes/d.views.where(d.views>0)).round(5);d['comment_rate']=(d.comments/d.views.where(d.views>0)).round(6)
d['settled']=d.age_days>=30
d=d.sort_values(['creator_id','uploaded_at']).reset_index(drop=True)
g=d.groupby('creator_id').views
d['usual_views_before']=g.transform(lambda v:v.shift(1).rolling(10,min_periods=3).median()).round(0)
d['views_vs_usual']=(d.views/d.usual_views_before.where(d.usual_views_before>0)).round(3)
d=d['video_id creator_id niche tier upload_date_ist upload_hour_ist upload_weekday title duration_sec category audio_language tags description_length has_captions paid_promotion views likes comments like_rate comment_rate usual_views_before views_vs_usual age_days settled collected_at'.split()]
d.to_csv(sys.argv[2],index=False)
print(d.shape);print(d.isna().mean()[lambda s:s>0].round(4).to_dict());print('zero views',(d.views==0).sum(),'missing',d.views.isna().sum(),'paid',d.paid_promotion.mean(),'settled',d.settled.sum(),'dur',d.duration_sec.min(),d.duration_sec.max(),'creators',d.creator_id.nunique());print(d.groupby('niche').agg(videos=('views','size'),med_views=('views','median'),like=('like_rate','median'),com=('comment_rate','median'),paid=('paid_promotion','mean')).round(4))
