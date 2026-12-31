import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('categories',__file__)
import sys;sys.path.insert(0,f"{paths.work('categories')}")
import pandas as pd,numpy as np;from app.agents.trend_scout.category_tree import CATS
L="0:7;1:27/20;2:33;3:44;4:46;5:41;6:29;7:9;8:33;9:26;10:7/9;11:32/29/30;12:17;13:48/39/43;14:15;15:43;16:33/47;17:48;18:29;19:43/32/39;20:48/32;21:48;22:8/7;23:48;24:25/24/5;25:43;26:13;27:30/32;28:41;29:33;30:14;31:15;32:14;33:4;34:24;35:8/2;36:15;37:27/25;38:16;40:32/13/29;41:17;42:18/20;43:17;44:25/27;45:7;46:31/29/30;47:34;48:29;49:44/45;50:15;51:31/29;52:13/14;53:21;54:12;55:45;56:30;57:13;58:44;59:39;60:14/32;61:0/14;62:42;63:33/34;64:44;65:30;66:7/8;67:7;68:42;69:45/44;70:47;71:43/39;72:30;73:44;74:41;75:34;76:15;77:4;78:17;79:24;80:4;81:34/44;82:8/7;83:39/42;84:8;85:14;86:7/8;87:24/25;88:0;89:39/43;90:25;91:7;92:45/32;93:5/25;94:39;95:7;96:43;97:4/43;98:8/7;99:26;100:12/7;101:39;102:40;103:29;104:39;105:15;106:9;107:41;108:15/45;109:39;110:48;111:4;113:48;114:28;115:33/10;116:30;117:15;118:36;119:41;120:22/23;121:8/7;122:14;123:41;124:7;125:12/14;126:13/14;127:24;128:39;129:14;130:48/26;131:23/33;132:48/44;133:9;134:17;135:15;136:41;137:41;138:13/14;139:14;140:32;141:41;142:13/32;143:0;144:39/5;145:2;146:27;147:7;148:7;149:34/33"
d=pd.read_pickle(f"{paths.work('categories')}d.pkl");s=d.sample(150,random_state=77).reset_index(drop=True);R=[]
for x in L.split(';'):
    n,v=x.split(':');n=int(n);v=[int(q) for q in v.split('/')];r=s.loc[n];ok=r['cat'] in v;R.append((ok,r.p,CATS[r['cat']][0]in[CATS[q][0] for q in v]))
    if not ok:print(n,round(r.p,2),CATS[r['cat']][1],'<- should be',[CATS[q][1] for q in v],'|',r.title[:60])
R=pd.DataFrame(R,columns=['ok','p','sector']);print(len(R),'category right',R.ok.mean().round(3),'sector right',R.sector.mean().round(3));
for c in(.4,.5,.6):print(c,'kept',(R.p>c).mean().round(2),'right',R.ok[R.p>c].mean().round(3))
