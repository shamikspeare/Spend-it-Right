"""Campaign Auditor, part 4: copy-paste comments and bursts, after CollATe's workflow (arXiv 2005.06243): find bursts, then compare how alike the comments are."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('campaign_auditor',__file__)
import json,gzip,re,collections,numpy as np,pandas as pd,datetime as dt
D=f'{paths.CREATOR_LISTS}'
def norm(t): return re.sub(r'\s+',' ',re.sub(r'[^\w\s]|\d|_','',t.lower())).strip()
def shingles(t): return {t[i:i+5] for i in range(max(1,len(t)-4))}
def run(videos):
    """videos: iterable of dicts (v,c,p,k). Long comments only (25+ letters), because short praise repeats naturally."""
    by=collections.defaultdict(list)
    for d in videos:
        for a,t,l,r,x in d['k']: by[d['c']].append((d['v'],a,t,norm(x)))
    seen=collections.Counter();
    for c,L in by.items():
        for s in {n for *_,n in L if len(n)>=25}: seen[s]+=1
    out={}
    for c,L in by.items():
        lg=[x for x in L if len(x[3])>=25];idx=collections.defaultdict(list);dup=set()
        S=[shingles(x[3]) for x in lg]
        # near copies: 80%+ shared 5-letter pieces, by different people
        for i,s in enumerate(S):
            cand=collections.Counter()
            for g in s: cand.update(idx[g]) if len(idx[g])<60 else None
            for j,m in cand.items():
                if m/len(s|S[j])>=.8 and lg[i][1]!=lg[j][1]: dup|={i,j}
            for g in s: idx[g].append(i)
        # how many different lines are repeated: a giveaway or slogan repeats one line, bought comments rotate many
        lines=collections.defaultdict(set)
        for i in dup: lines[lg[i][3][:40]].add(lg[i][1])
        tmpl=sum(len(x)>=3 for x in lines.values());far=len({(x[3]) for x in lg if len(x[3])>=35 and seen[x[3]]>=2})
        multi=collections.Counter((x[0],x[1]) for x in L);one=sum(n for n in multi.values() if n>=4)/max(1,len(L))
        # burst: share of a video's comments posted in its busiest 10 minutes
        V=collections.defaultdict(list)
        for v,a,t,n in L: V[v].append(dt.datetime.fromisoformat(t.replace('Z','+00:00')).timestamp())
        b=[]
        for T in V.values():
            if len(T)>=30: T=np.sort(T);b.append(max(np.searchsorted(T,T+600)-np.arange(len(T)))/len(T))
        out[c]=dict(comments=len(L),long_comments=len(lg),copied_share=len(dup)/len(lg) if len(lg)>=30 else np.nan,elsewhere=np.mean([seen[x[3]]>=3 for x in lg]) if len(lg)>=30 else np.nan,same_person_share=one,copied_lines=tmpl,lines_seen_elsewhere=far,burst=np.median(b) if b else np.nan)
    return pd.DataFrame.from_dict(out,orient='index')
if __name__=='__main__':
    r=run(json.loads(l) for l in gzip.open(paths.work('comments')+'comments_2026-12-28.jsonl.gz','rt'));r.to_pickle(f"{paths.work('campaign_auditor')}cp.pkl")
    print(r.describe(percentiles=[.5,.9,.95,.98]).round(3).to_string())
    print(r[r.copied_share>=.1].sort_values('copied_share',ascending=False)[['copied_share','burst','copied_lines','lines_seen_elsewhere']].round(2).to_string())
