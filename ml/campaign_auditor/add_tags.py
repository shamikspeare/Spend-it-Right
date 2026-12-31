"""Adds three tags to creators_india.csv. Every other column keeps its exact text; rerunning replaces only these. Run after live_tables.py.
audience: who the videos seem made for (an estimate from the videos). video_languages: spoken in 20%+ of the last 40 long videos, most used first; the older 'language' column is left alone.
region: the home of the main language. Hindi, English and other wide languages count as all India (Shamik's rule)."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
import csv,io,os,pandas as pd
REGION=dict(ta='Tamil Nadu',te='Andhra Pradesh and Telangana',kn='Karnataka',ml='Kerala',mr='Maharashtra',bn='West Bengal',gu='Gujarat',pa='Punjab',bho='Bihar and eastern Uttar Pradesh',**{'as':'Assam','or':'Odisha','kok':'Goa'})
OWN=['audience','video_languages','region'];F=str(paths.config.CREATORS);rd=lambda f:pd.read_csv(paths.AUDITOR+f+'.csv',keep_default_na=False).set_index('creator_id')
def tags(i,row,A,L):
    l=L.get(i,'');main=(l or row['language']).split(' ')[0].split('-')[0].lower()
    return [A.get(i,''),l,(REGION.get(main,'All India') if main else '')]
if __name__=='__main__':
    a=rd('audience');A=a.astype(float).idxmax(axis=1);L=rd('languages').languages.reindex(A.index).fillna('')  # only creators whose videos were read
    raw=open(F,newline='',encoding='utf-8').read();R=list(csv.DictReader(io.StringIO(raw,newline='')));keep=[c for c in R[0] if c not in OWN];o=io.StringIO(newline='')
    w=csv.writer(o,lineterminator='\r\n' if '\r\n' in raw else '\n');w.writerow(keep+OWN)
    for x in R:w.writerow([x[c] for c in keep]+tags(x['creator_id'],x,A,L))
    open(F+'.tmp','w',newline='',encoding='utf-8').write(o.getvalue());os.replace(F+'.tmp',F)
    d=pd.read_csv(F);print(len(d),'creators');[print(d[c].value_counts(dropna=False).to_dict()) for c in('audience','region')]
