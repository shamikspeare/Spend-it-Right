"""Step before clf.py: turns every long video's title and tags into meaning vectors (V.npy), with potion-multilingual-128M. Rows are sorted as in clf.py."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('categories',__file__)
import numpy as np,pandas as pd;from model2vec import StaticModel
d=pd.read_csv(paths.RAW+'indian_videos_5y.csv',usecols=['creator_id','title','tags','age_days','collected_at'],low_memory=False)
d['t']=(pd.to_datetime(d.collected_at,utc=True).dt.tz_localize(None)-pd.Timestamp('2021-12-27')).dt.total_seconds()/86400-d.age_days;d=d.sort_values(['creator_id','t']).reset_index(drop=True)
t=d.title.fillna('')+' '+d.tags.fillna('').str.replace('|',' ',regex=False).str[:200]
e=StaticModel.from_pretrained('minishlab/potion-multilingual-128M').encode(t.tolist());e=e/np.maximum(np.linalg.norm(e,axis=1,keepdims=True),1e-6);np.save('V.npy',e.astype('float32'));print(e.shape)
