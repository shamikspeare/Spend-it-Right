"""SponsorBlock (CC BY-NC-SA 4.0) segment rows for our videos only; submitter ids are dropped."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('campaign_auditor',__file__)
import subprocess,csv,sys,pandas as pd
D=f'{paths.CREATOR_LISTS}'
ids=set(pd.read_csv(paths.RAW+'indian_videos_5y.csv',usecols=['video_id']).video_id)|set(pd.read_csv(paths.RAW+'indian_shorts.csv',usecols=['video_id']).video_id)
print('our videos',len(ids),flush=True)
p=subprocess.Popen(['curl','-sSL','https://huggingface.co/datasets/labofsahil/sponsorblock-dataset/resolve/main/sponsorTimes.csv'],stdout=subprocess.PIPE,bufsize=1<<22)
import io
f=io.TextIOWrapper(p.stdout,encoding='utf8',errors='replace',newline='');h=next(f).strip().split(',');n=0
k=[h.index(c) for c in('videoID','startTime','endTime','votes','timeSubmitted','views','category','actionType','videoDuration','hidden','shadowHidden')]
w=csv.writer(open(paths.work('campaign_auditor')+'sponsorblock_rows.csv','w'));w.writerow([h[i] for i in k])
for l in f:
    n+=1
    if l[:11] in ids and l[11:12]==',':
        r=next(csv.reader([l]))
        if len(r)>16: w.writerow([r[i] for i in k])
print('rows read',n,'curl',p.wait())
