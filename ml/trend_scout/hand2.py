import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('categories',__file__)
import sys;sys.path.insert(0,f"{paths.work('categories')}")
import pandas as pd,numpy as np;from app.agents.trend_scout.category_tree import CATS
L="0:44;1:48;2:41;3:9/7;4:0;5:7;6:27/4;7:8/7;8:19/36/7;9:14/13;10:33/9;11:9/7/33;12:47/40/33/32;13:10/8;14:34;15:32/43;16:26;17:48/39/32;18:31;19:44;20:31;21:15;22:45/44;23:33;24:43/9;25:29/32;26:8/7;27:26;28:43;29:19;30:34;31:1/36;32:32/30;33:27;34:42/43/44;35:15/16/17/18/19;36:33/34;37:30;38:37/14;39:8/7/12;40:42/44/43;41:4;42:8/7;43:33;44:0/12;45:43;46:17;47:15;48:32/48;49:42;50:41;51:35;52:45;53:0;54:33;55:4;56:7;57:31/29;58:8/7;59:2;60:7;61:24/25;62:43/39;63:14;64:9/7;65:9;66:33/47;67:27/12;68:41;69:14;70:11/39/27/12;71:41;72:32;73:30;74:8/7;75:7/8;76:30;77:14/10;78:0/14;79:41"
d=pd.read_pickle(f"{paths.work('categories')}d.pkl");P=np.load(f"{paths.work('categories')}P.npy");Q=np.load(f"{paths.work('categories')}Q.npy");ix=d.sample(80,random_state=5).index.values
for nm,M in(('no creator prior',Q),('with creator prior',P)):
    R=[]
    for x in L.split(';'):
        n,v=x.split(':');i=ix[int(n)];v=[int(q) for q in v.split('/')];a=M[i].argmax();R.append((a in v,CATS[a][0] in [CATS[q][0] for q in v],M[i].max()))
        if M is P and a not in v:print(n,CATS[a][1],'|',d.title[i][:50])
    R=np.array(R,float);print(nm,'category',R[:,0].mean().round(3),'sector',R[:,1].mean().round(3),'| if sure (>.5): kept',(R[:,2]>.5).mean().round(2),'right',R[R[:,2]>.5,0].mean().round(3))
a=P.argmax(1);print({CATS[k][1]:int(n) for k,n in enumerate(np.bincount(a,minlength=49))})
r=pd.to_datetime(d.upload_date_ist)>='2026-10-01';print('fewest per week, last 12 weeks',sorted([(round(n/12,1),CATS[k][1]) for k,n in enumerate(np.bincount(a[r],minlength=49))])[:12])
