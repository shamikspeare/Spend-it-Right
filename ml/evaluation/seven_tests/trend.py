"""Trend labels as they would have been on 28 Oct 2026: weekly shares cut after the week ending 25 Oct; then what really happened in the next 6 weeks."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('planner_tests',__file__)
import torch,numpy as np,pandas as pd
from chronos import BaseChronosPipeline
torch.set_num_threads(2);H=6;e=.35;o=pd.read_parquet('weekly.parquet');print(o.kind.unique());o=o[o.kind=='cat'];pv=lambda c:o.pivot(index='topic',columns='week',values=c)
S0=pv('share');N0=pv('uploads');cut=pd.Timestamp('2026-10-19');S=S0.loc[:,:cut];A=S.values.astype('float32');N=N0.loc[:,:cut].values
p=BaseChronosPipeline.from_pretrained('amazon/chronos-3-base',device_map='cpu',dtype=torch.float32)
q,_=p.predict_quantiles([torch.tensor(a) for a in A],prediction_length=H,quantile_levels=[.1,.5,.9]);q=np.stack([np.asarray(x).reshape(H,3) for x in q]).clip(0).mean(1);b=A[:,-8:].mean(1);g=(q+e)/(b+e)[:,None]
real=(S0.loc[:,cut+pd.Timedelta(days=7):].iloc[:,:H].mean(axis=1).values+e)/(b+e)
d=pd.DataFrame(dict(topic=S.index,uploads=N[:,-8:].mean(1).round(1),forecast_change_pct=((g[:,1]-1)*100).round(),real_change_pct=((real-1)*100).round()))
d['label']=np.select([d.uploads<3,g[:,1]>1.1,g[:,1]<1/1.1],['too few videos','growing','fading'],'steady');d.to_csv('trend_oct.csv',index=False);print(d.sort_values('forecast_change_pct').to_string())
