import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import sys
exec(open(paths.near(__file__)+'fetch.py').read().split("b=pd.read_csv")[0])
K=set(json.loads(l)['id'] for l in open('nc.jsonl'))|set(pd.read_csv(f'{paths.CREATOR_LISTS}creators.csv').channel_id)
def s1(q):
    n,lang,t=q
    try: r=requests.get(B+'search',params=paths.with_key(dict(part='snippet',type='video',q=t,regionCode='IN',relevanceLanguage=lang,order='viewCount',videoDuration='medium',publishedAfter='2025-10-01T00:00:00Z',maxResults=50)),timeout=40)
    except requests.RequestException: return q,None
    return q,(r.json().get('items',[]) if r.status_code==200 else r.text[:200])
def run(Q):
    new={}; st=[]
    with ThreadPoolExecutor(4) as x:
        for q,its in x.map(s1,Q):
            if not isinstance(its,list): print('ERR',q,its); continue
            a={i['snippet']['channelId'] for i in its}; f=a-K-set(new); st.append((q[2],len(a),len(f)))
            for k in f: new[k]=q
            open('sq.jsonl','a').write(json.dumps(dict(q=q,ch=list(a)))+'\n')
    L=list(new); o=open('nc.jsonl','a'); big=0; per={}
    for i in range(0,len(L),50):
        for it in (get('channels',part='snippet,statistics,topicDetails,brandingSettings,contentDetails',id=','.join(L[i:i+50]),maxResults=50) or {}).get('items',[]):
            q=new[it['id']]; it['src']='search'; it['al']=q[1]; it['qn']=q[0]; o.write(json.dumps(it)+'\n')
            if int(it['statistics'].get('subscriberCount',0))>=60000 and it['snippet'].get('country') in('IN',None): per[q[2]]=per.get(q[2],0)+1
    o.close()
    for a in st: print(a,per.get(a[0],0))
    print('new 60k+ Indian',sum(per.values()),'extra units',used)
if __name__=='__main__':
    run([('PO','hi','राजनीति विश्लेषण'),('PO','hi','modi government explained hindi'),('PO','ta','அரசியல் விமர்சனம்'),('HE','hi','वजन कम कैसे करें'),('HE','hi','gym workout hindi'),('HE','te','ఆరోగ్య చిట్కాలు'),('FO','hi','रेसिपी'),('FO','ta','சமையல்'),('ED','hi','science facts hindi explained'),('BE','hi','makeup tutorial hindi'),('BE','te','makeup skincare telugu'),('FI','hi','शेयर बाजार निवेश'),('TR','hi','travel vlog hindi')])
