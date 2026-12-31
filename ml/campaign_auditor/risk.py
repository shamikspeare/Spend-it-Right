"""Campaign Auditor, part 6: risky subjects, found by clear words in titles and kept with the video ids as evidence.
Yama's own answers on titles were tried first and were wrong too often (for example food drinks as alcohol), so words decide here
and the co-pilot's language model reads the shortlist's titles again."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('campaign_auditor',__file__)
import pandas as pd,re,json
D=f'{paths.CREATOR_LISTS}'
W=dict(
betting=r'\bbetting\b|\bcasino\b|\bsatta\b|\bteen ?patti\b|\brummy\b|\b1x ?bet\b|\bparimatch\b|\bstake\.com\b|\bdream ?11\b|\bmy ?11 ?circle\b|\baviator (game|app)|\blottery\b|सट्टा|जुआ|लॉटरी',
quick_money=r'\b(double|triple) your money\b|\bget rich quick\b|\bmlm\b|\bnetwork marketing\b|\bmemecoins?\b|\bmeme coins?\b|\bcrypto\w*\b|\bbitcoin\b|\bbinary trading\b|\bforex\b|\bprop firms?\b|\bearn(ing)? app\b|\bpaise kamane wala app\b|क्रिप्टो|बिटकॉइन',
adult=r'\bsex\b|\bsexual\w*|\bsexy\b|\bporn\w*|\bp\*rn\b|\bmasturbat\w+|\berotic\b|सेक्स|हस्तमैथुन',
alcohol_tobacco_drugs=r'\balcohol\w*\b|\bwhisk(e)?y\b|\bbeer\b|\bvodka\b|\bwine\b|\bdaru\b|\bdaaru\b|\bsharab\w*\b|\bcigarettes?\b|\bsmoking\b|\bvap(e|ing)\b|\bhookah\b|\bgutkha\b|\bdrugs\b|\bweed\b|\bcocaine\b|शराब|दारू|सिगरेट|गुटखा',
crime=r'\bmurders?\b|\brape\w*\b|\bserial killer\b|\bterrorists?\b|\bkidnap\w*\b|\bsuicide\b|हत्या|बलात्कार|आत्महत्या|मर्डर',
politics=r'\bmodi\b|\bbjp\b|\bcongress party\b|\brahul gandhi\b|\bamit shah\b|\byogi adityanath\b|\bkejriwal\b|\belections?\b|\bneta ?ji\b|\bhindu[- ]muslim\b|\bchief minister\b|मोदी|चुनाव|राहुल गांधी|बीजेपी',
insults=r'\bgaali\w*\b|\bdiss ?track\b|\broast(ed|ing)?\b(?!.*(chicken|coffee|recipe|masala|peanut|makhana|chana|papad|gosht|beef|mutton|meat|potato|veg))|\bbeizz?ati\b|\bexposed\b|बेइज्जती')
R={k:re.compile(v,re.I) for k,v in W.items()}
def run():
    v=pd.read_csv(paths.RAW+'indian_videos.csv',usecols=['video_id','creator_id','niche','title','upload_date_ist']).dropna().sort_values('upload_date_ist').groupby('creator_id').tail(50)
    for k,r in R.items(): v[k]=v.title.str.contains(r)
    v.loc[v.niche=='Food','insults']=False
    return v
if __name__=='__main__':
    import warnings;warnings.filterwarnings('ignore')
    v=run();o=[]
    for c,g in v.groupby('creator_id'):
        d=dict(creator_id=c,titles_read=len(g))
        for k in W: d[k]=int(g[k].sum());d[k+'_videos']=' '.join(g.video_id[g[k]].tail(3))
        o.append(d)
    r=pd.DataFrame(o).set_index('creator_id');r.to_csv(paths.AUDITOR+'risk.csv')
    for k in W:
        print('==',k,'titles',int(v[k].sum()),'creators 1+',(r[k]>0).sum(),'10%+',(r[k]/r.titles_read>=.1).sum())
        print('\n'.join(v.title[v[k]].sample(min(9,int(v[k].sum())),random_state=3).str.slice(0,100)))
