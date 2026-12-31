"""Campaign Auditor, last step: one answer per creator. audit() is what the co-pilot calls; settle.py turns it into spend.
clear = normal spend, check first = half paid now and half after the numbers are checked, hold = not picked, next best creator steps in.
Hold needs two different checks to agree, one of them strongly. One check alone is only 'check first'. (Rules and detector read the same counts in different ways; growth and comments are separate data.) A flag means 'check this', never 'fake'."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
import pandas as pd,numpy as np,json,collections,datetime as dt
P=f'{paths.AUDITOR}';D=f'{paths.CREATOR_LISTS}';C=paths.work('campaign_auditor')
SPEND={'clear':1.0,'check first':.5,'hold':0.0};READ_ON='2026-12-27';FRESH_DAYS=30
SUBJECT=dict(betting='betting',quick_money='crypto or quick-money tips',adult='adult subjects',alcohol_tobacco_drugs='alcohol, tobacco or drugs',crime='crime',politics='politics',insults='roasts or public fights')
AUD=('kids','students','young_adults','families','professionals','patients')
def languages():
    """Main languages by the last 40 long videos' audio language; the creator list fills gaps."""
    v=pd.read_csv(paths.RAW+'indian_videos_5y.csv',usecols=['creator_id','upload_date_ist','audio_language']).sort_values('upload_date_ist');v['l']=v.audio_language.str.lower().str.split('-').str[0].replace({'zxx':None,'und':None})
    g=v.groupby('creator_id').tail(40).dropna(subset=['l']).groupby('creator_id').l.value_counts(normalize=True);m=g[g>=.2].reset_index().groupby('creator_id').l.agg(' '.join)
    c=pd.read_csv(D+'creators_india.csv').set_index('creator_id');return m.reindex(c.index).fillna(c.language)
def table():
    d=pd.read_csv(P+'number_checks.csv').set_index('creator_id');d['reasons']=d.reasons.fillna('')
    for f in('detector.csv','growth.csv','mood.csv','risk.csv'): d=d.join(pd.read_csv(P+f).set_index('creator_id'))
    d=d.join(pd.read_pickle(C+'cp.pkl')[['copied_share','burst','copied_lines','lines_seen_elsewhere']])
    A=pd.DataFrame({y[1]:y[2] for y in map(json.loads,open(C+'yama_labels.jsonl')) if y[0]=='audience'}).T;d['audience']=A.idxmax(axis=1).reindex(d.index);d=d.join(A.add_prefix('aud_'))
    d['languages']=languages().reindex(d.index)
    c=pd.read_csv(D+'creators_india.csv').set_index('creator_id');d['subs_per_life_view']=(c.subscribers/c.total_channel_views.where(c.total_channel_views>0)).reindex(d.index)
    # bought comments rotate many ready-made lines in minutes; a giveaway or slogan repeats one or two
    d['copied']=(d.copied_share>=.1)&(d.burst>=.3)&(d.copied_lines>=4)
    d['negative_rank']=d.negative.where(d.mood_comments>=50).groupby(d.niche).rank(pct=True);return d
def evidence(x):
    """Returns {kind: (strength 1 or 2, reasons)}. Four kinds: rules, detector, growth, comments."""
    e={};s=lambda t:[r for r in str(t).split(' | ') if r and r!='nan']
    if x.numbers in('several odd signs','something to check'): e['rules']=(2 if x.numbers=='several odd signs' else 1,s(x.reasons))
    if x.alarm in('strong','some'): e['detector']=(2 if x.alarm=='strong' else 1,s(x.detector_reasons) or ['Looks like our examples of bought views, likes or subscribers'])
    g=[t for c,z,t in((x.daily_z,-3.5,'New views yesterday came with very few new likes'),(x.since2025_z,-3.5,'Views added since 2025 came with very few likes')) if pd.notna(c) and c<z]
    if pd.notna(x.sub_growth_z) and x.sub_growth_z>3.5: g.append('Subscribers grew since 2025 without matching video views (Shorts may explain it)')
    if g: e['growth']=(1,g)
    if x.copied: e['comments']=(2,[f'{x.copied_share:.0%} of longer comments are near copies, posted within minutes'])
    return e
def audit(x,audience=(),avoid=(),language=(),today=None):
    """x: a row of table(), or None for a creator we never checked.
    audience: any of AUD. avoid: subjects from SUBJECT. language: codes such as hi, en, ta. Empty means the brand did not say."""
    bad=[a for a in audience if a not in AUD]+[s for s in avoid if s not in SUBJECT]
    if bad: raise ValueError(f'unknown audience or subject: {bad}')
    if x is None: return dict(label='check first',spend=.5,fit='unknown',engagement_allowed=False,evidence=0,reasons=['This creator has not been checked yet'],notes=[],ask=['Ask for YouTube Studio screenshots of traffic sources and audience'])
    e=evidence(x);kinds=len(e);top=max([v[0] for v in e.values()],default=0);why=[r for v in e.values() for r in v[1]];note,ask=[],[]
    level=2 if kinds>=2 and top==2 or kinds>=3 else 1 if kinds else 0
    nl,nc=bool(x.n_likes),bool(x.n_comments)
    if not nl and not nc: level=max(level,1);why.append('Likes and comments are hidden or too few to judge')
    elif not nl: level=max(level,1);why.append('Likes are hidden, so only comments could be checked')
    elif not nc: note.append('Comments are off or very few'+(', which is normal for children\'s videos' if x.audience=='kids' else ''))
    if level: ask.append('Ask for YouTube Studio screenshots of traffic sources (a big "YouTube advertising" share explains views without likes) and audience')
    if pd.notna(x.negative_rank) and x.negative_rank>.95: note.append(f'More negative comments than similar creators ({x.negative:.0%}); read a few before signing')
    if pd.notna(x.ad_mood_change) and x.ad_mood_change<-.2: note.append('Comments get clearly colder on sponsored videos')
    # 0.0147 = the typical subscriber-exchange channel of 10K-60K subscribers in ABOME (32 real channels, 2019); ours are typically 0.0037
    if x.subs_per_life_view>=.0147: note.append('Many subscribers for the views this channel ever had, like channels that swap subscribers (deleted old videos can also cause this)');ask.append('Ask for the YouTube Studio subscriber sources screenshot')
    if x.steadiness<=10: note.append('Views swing a lot from video to video')
    fit='good';why_fit=[]
    for s in avoid:
        n,t=x[s],x.titles_read
        if pd.notna(n) and n/t>=.1: fit='poor';why_fit.append(f'{n:.0f} of the last {t:.0f} titles are about {SUBJECT[s]}')
        elif n>0: note.append(f'{n:.0f} recent title(s) may touch {SUBJECT[s]}');ask.append('Look at these videos: '+str(x[s+'_videos']))
    if audience and fit!='poor':
        a=sum(x['aud_'+k] for k in audience)
        if pd.isna(a): fit='some';note.append('Audience not known')
        elif a<.12: fit='poor';why_fit.append('Made mostly for '+x.audience.replace('_',' '))
        elif a<.4: fit='some'
    if language and fit!='poor':
        l=set(str(x.languages).split()) if pd.notna(x.languages) else set()
        if l and not l&set(language): fit='poor';why_fit.append('Speaks '+'/'.join(sorted(l))+', not the campaign language')
        elif not l: note.append('Language not known')
    if (dt.date.fromisoformat(str(today)) if today else dt.date.today())-dt.date.fromisoformat(READ_ON)>dt.timedelta(FRESH_DAYS): note.append(f'Numbers were read on {READ_ON}; read them again before paying')
    lab=['clear','check first','hold'][level]
    return dict(label=lab,spend=SPEND[lab],fit=fit,engagement_allowed=top<2,evidence=kinds,reasons=why+why_fit,notes=note,ask=ask)
if __name__=='__main__':
    d=table();a=pd.DataFrame({i:audit(x,today='2026-12-28') for i,x in d.iterrows()}).T
    for k in('label','spend','engagement_allowed','evidence'): d[k]=a[k]
    for k in('reasons','notes','ask'): d['why' if k=='reasons' else k]=a[k].str.join(' | ')
    d.to_csv(P+'auditor.csv');print(d.label.value_counts().to_dict());print('kinds',d.evidence.value_counts().to_dict());print(d.languages.str.split().str[0].value_counts().head(8).to_dict(),'unknown',d.languages.isna().sum())
    print(d[d.label=='hold'].why.to_string())
    e=pd.DataFrame({i:audit(x,('students','young_adults'),('betting','adult','alcohol_tobacco_drugs'),('hi','en'),'2026-12-28') for i,x in d.iterrows()}).T;print(pd.crosstab(e.label,e.fit))
    # safe to share: new codes, no video ids, no handles, no channel ids, rounded numbers
    r=np.random.default_rng().permutation(len(d));s=pd.DataFrame(dict(creator=[f'Creator {i+1:04d}' for i in r],niche=d.niche.values,size=d.tier.values,label=d.label.values,why=d.why.values,notes=d.notes.values,audience=d.audience.values,languages=d.languages.values,loyalty=(d.loyalty/10).round().mul(10).values,steadiness=(d.steadiness/10).round().mul(10).values)).sort_values('creator');s.to_csv(P+'auditor_public.csv',index=False)
