import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
exec(open(paths.near(__file__)+'fetch.py').read().split("b=pd.read_csv")[0])
seen={}
def run(cat):
    tok=None;n=0
    for _ in range(4):
        p=dict(part='snippet',chart='mostPopular',regionCode='IN',maxResults=50)
        if cat: p['videoCategoryId']=cat
        if tok: p['pageToken']=tok
        r=get('videos',**p)
        if not r or not r.get('items'): break
        for i in r['items']: seen.setdefault(i['snippet']['channelId'],[i['snippet']['channelTitle'],i['snippet'].get('defaultAudioLanguage'),cat])
        n+=len(r['items']); tok=r.get('nextPageToken')
        if not tok: break
    print(cat,n)
for c in [0,1,17,20,22,23,24,25,26,27,28]: run(c)
print(len(seen),'units',used); json.dump(seen,open('pop.json','w'))
r=requests.get(B+'search',params=paths.with_key(dict(part='snippet',type='channel',q='हिंदी गेमिंग',regionCode='IN',maxResults=50)),timeout=40); print(r.status_code,r.text[:300] if r.status_code!=200 else [i['snippet']['title'] for i in r.json()['items']])
