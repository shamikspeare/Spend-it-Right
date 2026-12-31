"""Campaign Auditor, part 3: Yama (arunp0/yama-indic, Apache-2.0) labels a sample; small student models then cover everything (students.py).
Resumable: python3 yama_label.py <seconds>. Labels go to yama_labels.jsonl (private)."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('campaign_auditor',__file__)
import thx01,torch,json,gzip,random,sys,time,os,pandas as pd,re
D=f'{paths.CREATOR_LISTS}';O=f"{paths.work('campaign_auditor')}yama_labels.jsonl"
Q={'mood':{'mood':{'type':'choice','instructions':'What is this YouTube comment like?','criteria':{'positive':'praise, love, thanks or support','neutral':'a question, request, joke or ordinary remark','criticism':'disappointed or critical of the video or creator','hate':'insulting, abusive or hateful','spam':'advertising, links, self-promotion or begging for likes or subscribers'}}},
'risk':{'risk':{'type':'choice','instructions':'Which sensitive subject is this video title about?','criteria':{'none':'an ordinary, safe subject','betting':'real-money betting, casino or fantasy-money apps, not ordinary video games','get_rich':'quick money schemes, risky trading or crypto tips','adult':'sexual or adult content','alcohol_drugs':'alcohol, smoking or drugs','violence':'real violence, crime or death, not video games','abuse_fight':'insults, abuse, roasting or a public fight','politics_religion':'politics or religious conflict'}}},
'audience':{'audience':{'type':'choice','instructions':'Who is this YouTube channel mainly for, judging by its video titles?','criteria':{'kids':'young children','students':'school or college students and exam takers','young_adults':'young adults who like entertainment, gaming, tech or style','families':'parents, home cooks and families','professionals':'working people, investors and business owners','patients':'people with health questions'}}}}
def jobs():
    r=random.Random(0);c={};
    for l in gzip.open(paths.work('comments')+'comments_2026-12-28.jsonl.gz','rt'):
        d=json.loads(l)
        for i,k in enumerate(d['k']):
            if len(k[4].strip())>1: c.setdefault(d['c'],[]).append((d['v'],i,k[4][:300]))
    a=[]
    for x in sorted(c): a+=[('mood',f'{v}:{i}',t) for v,i,t in r.sample(c[x],min(8,len(c[x])))]
    v=pd.read_csv(paths.RAW+'indian_videos.csv',usecols=['video_id','creator_id','title','upload_date_ist']).dropna().sort_values('upload_date_ist').groupby('creator_id').tail(20)
    b=[('risk',i,t[:200]) for i,t in v.sample(5000,random_state=0)[['video_id','title']].values]
    e=[('audience',i,'\n'.join(x.str.slice(0,90).tail(10))) for i,x in v.groupby('creator_id').title]
    r.shuffle(a);return e+a[:5000]+b[:2500]
if __name__=='__main__':
    T=time.time();torch.set_num_threads(4);m=thx01.load('arunp0/yama-indic',device='cpu');f=m.model.forward
    def fw(*x,**k):
        with torch.autocast('cpu',dtype=torch.bfloat16): r=f(*x,**k)
        return tuple(t.float() if torch.is_tensor(t) and t.is_floating_point() else t for t in r)
    m.model.forward=fw
    done={tuple(json.loads(l)[:2]) for l in open(O)} if os.path.exists(O) else set()
    J=[j for j in jobs() if j[:2] not in done];print(len(J),flush=True);n=0
    with open(O,'a') as o:
        for kind in('audience','mood','risk'):
            K=[j for j in J if j[0]==kind]
            for i in range(0,len(K),128):
                if time.time()-T>float(sys.argv[1]): print('left',len(J)-n);sys.exit()
                b=K[i:i+128]
                for j,p in zip(b,m.predict_batch([x[2] for x in b],Q[kind],batch_size=32)): o.write(json.dumps([j[0],j[1],{k:round(z,3) for k,z in p['answers'][kind]['probabilities'].items()}])+'\n')
                n+=len(b);o.flush()
    print('all done')
