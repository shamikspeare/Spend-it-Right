"""How numbers are written for a manager in India. One place, so the bill, the explanation and the tests agree."""
def rupees(x):
    x=int(round(x));s=str(abs(x));h,t=s[:-3],s[-3:]
    while h:t=h[-2:]+','+t;h=h[:-2]
    return('-' if x<0 else '')+'₹'+t
def count(x):
    """1,234 -> 1,200; 282000 -> 2.8 lakh. Two or three figures are enough for a forecast."""
    a=abs(x);sign='-' if x<0 else ''
    if a>=1e7:return f'{sign}{a/1e7:.1f} crore'
    if a>=1e5:return f'{sign}{a/1e5:.1f} lakh'
    if a>=1e3:return f'{sign}{round(a,-2):,.0f}'
    return f'{sign}{a:.0f}'
def views(x):return count(x)+' views'
def percent(x):return f'{x:.0f}%'
def plural(n,one,many=None):return f'{n} '+(one if n==1 else many or one+'s')
AD={'short_mention':'shout-out in a video','segment':'sponsored segment in a video','full_video':'full video','youtube_short':'YouTube Short'}
SIZE={'S+':'over 50 lakh subscribers','S':'10 to 50 lakh subscribers','A':'5 to 10 lakh subscribers','B':'1 to 5 lakh subscribers','C':'60,000 to 1 lakh subscribers'}
AUDIENCE={'kids':'kids','students':'students','young_adults':'young adults','families':'families','professionals':'working professionals','patients':'people with a health concern'}
LANGUAGE={'hi':'Hindi','en':'English','ta':'Tamil','te':'Telugu','kn':'Kannada','ml':'Malayalam','mr':'Marathi','bn':'Bengali','gu':'Gujarati','pa':'Punjabi','or':'Odia','as':'Assamese','ur':'Urdu','bho':'Bhojpuri'}
GOAL={'views':'as many views as possible','balanced':'views and engagement together','engagement':'likes and comments'}
def subscribers(n):
    """With the three digits that YouTube itself shows: 6.74 lakh, 23.4 lakh, 1.23 crore."""
    u,w=(1e7,' crore') if n>=99.95e5 else (1e5,' lakh') if n>=1e5 else (1,'');x=n/u;return (f'{x:,.0f}' if not w or x>=100 else f'{x:.1f}' if x>=10 else f'{x:.2f}')+w
