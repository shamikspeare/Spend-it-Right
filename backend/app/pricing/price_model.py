"""Simulated creator prices. Every niche has its own factor; four video types; seasons; extras. No real quotes are used.
price('Tech', long_views=500000, video='full_video', season='Diwali') -> {'low','usual','high'} in rupees.
fame_score (0-100) is for S+ creators only: it adds 10% to 50% to the price. instagram_price() is an optional add-on for S+, S and A creators only.
Long-video types use the creator's usual long-video views on YouTube's older counting; a Short uses usual Shorts views."""
import json,os,math
M=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'price_settings.json')));B=('low','usual','high')
def size_factor(v):
    x,y=zip(*M['size_factor']);l=math.log(min(max(v,x[0]),x[-1]))
    for a,b,p,q in zip(x,x[1:],y,y[1:]):
        if l<=math.log(b)+1e-12:return math.exp(math.log(p)+(l-math.log(a))/(math.log(b)-math.log(a))*(math.log(q)-math.log(p)))
def nice(x):
    k=10**(math.floor(math.log10(x))-1);return int(round(x/k)*k)
def price(niche,long_views=None,shorts_views=None,video='segment',season='Normal weeks',extras=(),gst=False,tier=None,fame_score=None):
    n=M['niche_factor'][niche];t=M['video_types'][video];s=M['seasons'][season].get(niche,[0,0,0]);v=shorts_views if video=='youtube_short' else long_views
    if v is None or v!=v:return None
    r=M['rupees_per_view']['youtube_short' if video=='youtube_short' else 'long'];m=fame_extra(tier,fame_score);f=M['smallest_fee']['youtube_short' if video=='youtube_short' else 'long'];o={}
    for i,b in enumerate(B):
        p=max(v*r[i]*n*size_factor(v),f)*t[i]*(1+m[i])*(1+s[i]+sum(M['extras'][e][i] for e in extras));o[b]=nice(p*(1.18 if gst else 1))
    return o

def fame_score(subscribers,instagram_followers=None):
    """0 at 50 lakh subscribers, 100 at 5 crore (log scale); a confirmed Instagram following adds up to 20 points (10 lakh = 0, 5 crore = 20)."""
    a=M['fame'];g=lambda v,lo,hi:min(max(math.log(v/lo)/math.log(hi/lo),0),1);x=100*g(subscribers,*a['subscribers'])
    if instagram_followers and instagram_followers==instagram_followers:x+=a['instagram_points']*g(instagram_followers,*a['instagram'])
    return int(round(min(x,100)))
def fame_extra(tier,score):
    if tier not in M['fame']['tiers'] or score is None or score!=score:return (0,0,0)
    lo,hi=M['fame']['extra'];return (lo,lo+(hi-lo)*score/100,hi)
def instagram_price(niche,followers,tier):
    """One Instagram Reel. Followers x assumed share who watch x rupees per view x niche factor x size factor."""
    a=M['instagram_addon']
    if tier not in a['tiers'] or followers is None or followers!=followers:return None
    n=M['niche_factor'][niche];return {b:nice(max(followers*a['view_share'][i]*a['rupees_per_view'][i]*n*size_factor(followers*a['view_share'][1]),a['smallest_fee'])) for i,b in enumerate(B)}
