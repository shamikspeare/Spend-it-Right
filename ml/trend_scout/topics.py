import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('trends',__file__)
# Weekly topic histories: share of all uploads, and how well those videos did against the creator's usual level.
import pandas as pd,numpy as np,re
T={'sunscreen':r'sun ?screen|spf','skincare':r'skin ?care|glowing skin|face serum|moisturi[sz]er','acne':r'acne|pimple','makeup':r'make ?up|lipstick|foundation','hair care':r'hair ?care|hair ?fall|hair growth|shampoo|hair oil','perfume':r'perfume|fragrance','fashion haul':r'haul|outfits?','saree':r'saree|sari\b','jewellery':r'jewell?ery',
'budget phones':r'phones? under|budget (?:smart)?phone|under ?₹? ?\d+(?:k|,?000)','iphone':r'iphone','samsung':r'samsung|galaxy','laptop':r'laptops?|macbook','earbuds':r'earbuds|headphones?|tws','smartwatch':r'smart ?watch','camera':r'cameras?|dslr','smart tv':r'smart tv|\btv\b','ai tools':r'\bai\b|chatgpt|gemini','coding':r'coding|python|javascript|programming','web development':r'web dev|react|full ?stack',
'gta':r'\bgta','minecraft':r'minecraft','free fire':r'free ?fire','bgmi':r'bgmi|pubg','roblox':r'roblox','horror games':r'horror','cricket':r'cricket|\bipl\b|world cup',
'credit card':r'credit cards?','mutual fund':r'mutual funds?|\bsip\b','stock market':r'stock market|stocks?\b|nifty|share market','trading':r'trading|trader|intraday','ipo':r'\bipo\b','gold':r'\bgold\b','insurance':r'insurance','income tax':r'income tax|\bitr\b|tax saving','loan':r'\bloans?\b|\bemi\b','crypto':r'crypto|bitcoin','real estate':r'real estate|property|\bflats?\b','startup':r'start ?ups?|business ideas?','side income':r'earn money|passive income|side hustle',
'protein':r'protein|whey','weight loss':r'weight loss|fat loss|lose weight|belly fat','gym workout':r'workout|\bgym\b|exercise','yoga':r'\byoga\b','diabetes':r'diabet|blood sugar','diet':r'\bdiet\b','gut health':r'\bgut\b|digestion','sleep':r'\bsleep\b','mental health':r'anxiety|depression|mental health|stress',
'street food':r'street food','biryani':r'biryani','cake':r'\bcakes?\b','paneer':r'paneer','chicken recipe':r'chicken','breakfast':r'breakfast|nashta','snacks':r'snacks?','sweets':r'sweets?|mithai|halwa|laddu|ladoo','air fryer':r'air ?fryer','restaurants':r'restaurants?|cafe','millets':r'millets?|ragi',
'goa':r'\bgoa\b','kashmir':r'kashmir','ladakh':r'ladakh|\bleh\b','train journey':r'\btrain\b|vande bharat|railway','flight':r'flights?|airport|business class','hotels':r'hotels?|resort','thailand':r'thailand|bangkok|phuket','dubai':r'dubai','japan':r'japan','road trip':r'road ?trip','bike ride':r'\bbikes?\b|motorcycle',
'home tour':r'home ?tour|house ?tour','cleaning':r'cleaning|organi[sz]','daily vlog':r'daily vlog|\bvlog\b','pregnancy and baby':r'pregnan|\bbaby\b','wedding':r'wedding|shaadi','diwali':r'diwali|deepavali','shopping':r'shopping','kitchen':r'kitchen',
'jee neet':r'\bjee\b|\bneet\b','upsc':r'\bupsc\b|\bias\b','board exams':r'board exams?|class ?1[02]','english speaking':r'english speaking|spoken english|learn english','maths':r'maths?\b','physics':r'physics','history':r'history','space':r'\bspace\b|isro|nasa','study abroad':r'study abroad|\bvisa\b','standup comedy':r'stand ?up','roast':r'roast','challenge':r'challenge','podcast':r'podcast','movie review':r'movie review|trailer|reaction','electric vehicles':r'\bev\b|electric (?:car|scooter|bike)','car review':r'\bcars?\b|\bsuv\b'}
if __name__=='__main__':
    d=pd.read_csv(f'{paths.RAW}indian_videos_5y.csv',usecols=['creator_id','upload_date_ist','title','views','usual_views_before','age_days'],low_memory=False)
    d['t']=pd.to_datetime(d.upload_date_ist);tx=d.title.fillna('').str.lower()
    d['w']=d.t-pd.to_timedelta(d.t.dt.weekday,unit='D')
    d=d[(d.w>='2022-01-03')&(d.w<'2026-12-21')];tx=tx[d.index]
    weeks=pd.date_range('2022-01-03','2026-12-14',freq='7D');tot=d.groupby('w').size().reindex(weeks)
    d['lift']=np.log((d.views+100)/(d.usual_views_before+100)).clip(-3,3)
    out=[]
    def add(k,m,kind):
        s=d[m];n=s.groupby('w').size().reindex(weeks,fill_value=0)
        out.append(pd.DataFrame({'kind':kind,'topic':k,'week':weeks,'uploads':n.values,'share':(n/tot*1000).values,'lift':s.groupby('w').lift.mean().reindex(weeks).values,'creators':s.creator_id.nunique()}))
    for k,p in T.items(): add(k,tx.str.contains(p,regex=True),'hand')
    # automatic topics: common title phrases seen before the first test date, used by many creators
    from sklearn.feature_extraction.text import CountVectorizer
    v=CountVectorizer(ngram_range=(1,2),token_pattern=r'(?u)[^\W\d_][\w\u0900-\u0d7f]{2,}',min_df=60,binary=True,stop_words='english')
    pre=(d.w<'2025-06-01').values;v.fit(tx[pre]);X=v.transform(tx).tocsc();nm=v.get_feature_names_out()
    cid=d.creator_id.astype('category').cat.codes.values;c=np.asarray(X[pre].sum(0)).ravel();k=0
    for j in np.argsort(-c):
        r=X.indices[X.indptr[j]:X.indptr[j+1]];r=r[pre[r]];cr=cid[r]
        if len(np.unique(cr))<60 or np.bincount(cr).max()/len(r)>.15: continue
        m=np.zeros(len(d),bool);m[X.indices[X.indptr[j]:X.indptr[j+1]]]=True;add(nm[j],m,'auto');k+=1
        if k==300: break
    o=pd.concat(out);o.to_parquet(f"{paths.work('trends')}weekly.parquet")
    g=o[(o.kind=='hand')&(o.week>='2025-12-15')].groupby('topic').uploads.mean().sort_values();print(g.round(1).to_string());print(o.groupby('kind').topic.nunique())
