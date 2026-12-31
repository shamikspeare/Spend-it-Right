"""Trend Scout: label each topic growing / steady / fading for the next 6 weeks.
Input: weekly.parquet from topics.py (complete weeks to 20 Dec 2026). Output: category_trends_now.csv
Forecast: Chronos-3 base, used as downloaded (no training). The views column is a separate signal; do not multiply view predictions by growth."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('trends',__file__)
import sys,torch,numpy as np,pandas as pd
from chronos import BaseChronosPipeline
MODEL=sys.argv[1] if len(sys.argv)>1 else 'amazon/chronos-3-base';HERE=sys.argv[2] if len(sys.argv)>2 else '.'
H=6;e=.35;UP=1.1
o=pd.read_parquet(f'{HERE}/weekly.parquet');o=o[o.kind=='cat'];pv=lambda c:o.pivot(index='topic',columns='week',values=c)
S=pv('share');A=S.values.astype('float32');N=pv('uploads').values;L=np.nan_to_num(pv('lift').values)
p=BaseChronosPipeline.from_pretrained(MODEL,device_map='cuda' if torch.cuda.is_available() else 'cpu',dtype=torch.float32)
q,_=p.predict_quantiles([torch.tensor(a) for a in A],prediction_length=H,quantile_levels=[.1,.5,.9])
q=np.stack([np.asarray(x).reshape(H,3) for x in q]).clip(0).mean(1);b=A[:,-8:].mean(1);g=(q+e)/(b+e)[:,None]
tot=(L*N).sum(0)/N.sum(0);k=slice(-26,None);lift=np.exp(((L-tot)[:,k]*N[:,k]).sum(1)/(N[:,k].sum(1)+10))
ly=(A[:,-52:-52+H].mean(1)+e)/(A[:,-60:-52].mean(1)+e)
d=pd.DataFrame({'topic':S.index,'uploads_per_week':N[:,-8:].mean(1).round(1),'forecast_change_pct':((g[:,1]-1)*100).round(),'low_pct':((g[:,0]-1)*100).round(),'high_pct':((g[:,2]-1)*100).round(),'same_weeks_last_year_pct':((ly-1)*100).round(),'views_vs_creator_usual':lift.round(2)})
d['label']=np.select([d.uploads_per_week<3,g[:,1]>UP,g[:,1]<1/UP],['too few videos','growing','fading'],'steady')
d.sort_values(['label','forecast_change_pct'],ascending=[True,False]).to_csv(f'{HERE}/category_trends_now.csv',index=False)
print(d.label.value_counts().to_string());print(d[d.label.isin(['growing','fading'])].sort_values('forecast_change_pct').to_string());print(d[d.label=='steady'].sort_values('views_vs_creator_usual').iloc[[0,1,2,-3,-2,-1]].to_string())
