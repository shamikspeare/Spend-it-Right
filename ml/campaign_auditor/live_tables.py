"""Three small tables the live app reads, so it never has to open the big video file or the label cache:
languages.csv, audience.csv and copied_comments.csv in data/private/live/campaign_auditor/. Run after yama_label.py and copy_paste.py, before label."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
import json,pandas as pd
O=paths.AUDITOR;C=paths.work('campaign_auditor')
def languages():
    """Main languages by the last 40 long videos' audio language; the creator list fills gaps."""
    v=pd.read_csv(paths.RAW+'indian_videos_5y.csv',usecols=['creator_id','upload_date_ist','audio_language']).sort_values('upload_date_ist');v['l']=v.audio_language.str.lower().str.split('-').str[0].replace({'zxx':None,'und':None})
    g=v.groupby('creator_id').tail(40).dropna(subset=['l']).groupby('creator_id').l.value_counts(normalize=True);m=g[g>=.2].reset_index().groupby('creator_id').l.agg(' '.join)
    c=pd.read_csv(paths.config.CREATORS).set_index('creator_id');return m.reindex(c.index).fillna(c.language)
if __name__=='__main__':
    languages().rename('languages').to_csv(O+'languages.csv',index_label='creator_id')
    pd.DataFrame({y[1]:y[2] for y in map(json.loads,open(C+'yama_labels.jsonl',encoding='utf-8')) if y[0]=='audience'}).T.to_csv(O+'audience.csv',index_label='creator_id')
    pd.read_pickle(C+'cp.pkl').to_csv(O+'copied_comments.csv',index_label='creator_id');print('written to',O)
