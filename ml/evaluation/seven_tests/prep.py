import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('planner_tests',__file__)
import pandas as pd
d=pd.read_pickle('final/now/v.pkl');print(d.columns.tolist(),len(d));d['views']=d.pub_views;d.drop(columns=['pub_views','logU']).to_pickle('v.pkl')
