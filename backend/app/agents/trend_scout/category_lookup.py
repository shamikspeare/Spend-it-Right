"""Meaning model: any product word -> how close it is to each category. Downloads multilingual-e5-small on first use."""
from .category_tree import CATS;import numpy as np
from sentence_transformers import SentenceTransformer as S
m=S('intfloat/multilingual-e5-small',device='cpu')
A=[];K=[]
for i,(s,c,t,_) in enumerate(CATS):
    for x in [c]+[q.strip() for q in t.split(',')]:A.append(x);K.append(i)
K=np.array(K);VA=m.encode(['query: '+a for a in A],normalize_embeddings=True);VC=m.encode([f'query: {c}: {t}' for s,c,t,_ in CATS],normalize_embeddings=True)
def look(q):
    v=m.encode(['query: '+x for x in q],normalize_embeddings=True);s=v@VA.T;n=np.stack([np.sort(s[:,K==k],1)[:,-2:].mean(1) for k in range(len(CATS))],1);return .6*n+.4*(v@VC.T)
T={'sunblock lotion spf 50':0,'night cream':0,'aloe vera gel':0,'mascara':1,'nail polish':1,'anti dandruff treatment':2,'hair straightener':2,'cologne for men':3,'electric shaver':3,'denim jacket':4,'kurta set':4,'innerwear':4,'diamond ring':5,'smart ring':17,'running shoes':6,'trolley bag':6,'basmati rice':7,'ghee':7,'ready to cook masala paste':7,'potato wafers':8,'instant noodles':8,'protein bar':12,'gulab jamun mix':8,'swiggy':9,'pizza chain':9,'green tea':10,'cold drink':10,'yoga mat':[13,11],'resistance bands':11,'gym membership':11,'multivitamin tablets':12,'keto food':12,'sleep app':13,'therapy app':13,'glucometer':14,'pain relief spray':14,'online pharmacy':14,'5g phone':15,'power bank':15,'mechanical keyboard':16,'wifi router':[16,19,20],'neckband':17,'home theatre':[17,19],'action camera':18,'ring light':18,'dishwasher detergent tablets':36,'chimney':19,'ceiling fan':[19,35],'induction cooktop':19,'inverter ac':19,'LED television':19,'photo editing app':[20,18],'note taking app':20,'coding bootcamp':21,'ev car':22,'car wash kit':22,'electric scooty':23,'bike helmet':23,'demat account':24,'bitcoin exchange':24,'gold bonds':25,'tax filing app':25,'term life insurance':26,'buy now pay later':26,'accounting software for shops':27,'online store builder':27,'new flats in pune':28,'home tuition for class 9':29,'neet coaching':30,'ias preparation app':30,'german language course':31,'mba abroad':31,'science magazine':32,'luxury cruise':33,'trekking gear':33,'bus ticket app':34,'budget hostel':34,'mattress':35,'bed sheets':35,'indoor plants':35,'floor cleaner':36,'non stick pan':36,'mop':36,'feeding bottle':37,'kids learning toys':37,'dog food':38,'cat litter':38,'wedding photographer':[40,18],'rakhi gift box':40,'battle royale mobile game':41,'ps5 controller':42,'streaming app':44,'music app':44,'cricket bat':46,'fantasy sports app':46,'agarbatti':47,'horoscope app':47,'डिशवॉशर':[19,36],'मॉइस्चराइजर':0,'कुत्ते का खाना':38,'baal jhadne ka tel':2,'bacchon ke diaper':37,'sasta mobile phone':15,'सनस्क्रीन':0}
if __name__=='__main__':
    q=list(T);S_=look(q);a=S_.argmax(1);o=np.sort(S_,1);R=[]
    for i,x in enumerate(q):
        v=T[x] if isinstance(T[x],list) else [T[x]];ok=a[i]in v;top3=any(k in v for k in S_[i].argsort()[-3:]);R.append((ok,top3,CATS[a[i]][0]in[CATS[k][0] for k in v],o[i,-1]-o[i,-2]))
        if not ok:print(x,'->',CATS[a[i]][1],'| want',[CATS[k][1] for k in v],round(R[-1][3],3),'top3' if top3 else '')
    R=np.array(R,float);print(len(q),'right',R[:,0].mean().round(3),'in top 3',R[:,1].mean().round(3),'sector',R[:,2].mean().round(3))
    for t in(.005,.01,.02,.03):print('gap>',t,'kept',(R[:,3]>t).mean().round(2),'right',R[R[:,3]>t,0].mean().round(3))
    for x in['asdfgh','submarine parts','industrial bearings','condoms','lottery','solar panels']:s=look([x])[0];print(x,CATS[s.argmax()][1],s.max().round(3),(np.sort(s)[-1]-np.sort(s)[-2]).round(3))
