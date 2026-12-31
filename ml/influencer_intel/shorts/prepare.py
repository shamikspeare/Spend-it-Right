"""usage: prepare.py DIR. Copies the Shorts table from topics.py into DIR with the two columns build2.py expects. Shorts need no August 2026 correction, so views stay as they are."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('views_shorts',__file__)
import sys,os,pandas as pd
o=sys.argv[1];os.makedirs(o,exist_ok=True);d=pd.read_pickle('v.pkl').reset_index(drop=True);d['pub_views']=d.views.astype(float);d['views']=d.pub_views;d['logU']=0.;d.to_pickle(o+'/v.pkl');print(o,d.shape)
