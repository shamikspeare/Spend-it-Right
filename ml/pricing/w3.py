import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('pricing',__file__)
import json
src=open(f'{paths.HERE}/pricing/wb.py').read();exec(src[:src.index("R=lambda f:")])
PT='price_';M0=json.load(open('price_settings.json'));R=pd.read_pickle('R.pkl');C=pd.read_csv('creator_prices.csv');B=pd.read_csv('subtopic_prices.csv')
VT=['Short mention','Segment','Full video','YouTube Short'];NI=sorted(M0['niche_factor']);SH={'Entertainment and comedy':'Comedy and entertainment'}
def line(s,r,vals,head=False,fm={},bold=()):
    for j,v in enumerate(vals,1):
        x=s.cell(r,j,v.item() if isinstance(v,np.generic) else v);x.font=Font(name=A,size=10,bold=head or j in bold,color='FFFFFF' if head else '000000');x.alignment=Alignment(wrap_text=True,vertical='center' if head else 'top',horizontal='center' if head else None)
        if head:x.fill=H
        else:x.border=Border(bottom=thin)
        if j in fm and not head:x.number_format=fm[j]
def title(s,a,t,sub=None,size=14):
    s[a]=t;s[a].font=Font(name=A,bold=True,size=size)
    if sub:b='A'+str(int(a[1:])+1);s[b]=sub;s[b].font=Font(name=A,italic=True,size=10)
N0=R[R.season=='Normal weeks']
# overview
o=W.active;o.title='Overview';o.sheet_view.showGridLines=False;title(o,'A1','Creator prices by niche and video type','Simulated from published guides, normal weeks, all channel sizes. From and to cover the middle half of creators.')
line(o,4,['Niche']+[f'{v}: {k}' for v in VT for k in('from','typical','to')],True);o.row_dimensions[4].height=44
for i,n in enumerate(NI,5):
    q=N0[(N0.niche==n)&(N0.channel_size=='All sizes')].set_index('video_type');line(o,i,[n]+[q.loc[v,PT+k] for v in VT for k in('from','typical','to')],fm={j:RS for j in range(2,14)},bold=(1,3,6,9,12))
o.column_dimensions['A'].width=28
for j in range(2,14):o.column_dimensions[L(j)].width=12.5
T=['What the video types mean','Short mention: 15 to 30 seconds inside a long video.','Segment: 60 to 90 seconds inside a long video.','Full video: a long video made only for the brand.','YouTube Short: a separate vertical video, priced on the creator\'s usual Shorts views.','',
'How a price is worked out','Long videos: usual long-video views x ₹0.70 x niche factor x size factor. Low and high use ₹0.50 and ₹1.20. Smallest segment: ₹8,000.','Short mention = 0.7x a segment. Full video = 2x a segment.','YouTube Short: usual Shorts views x ₹0.30 x niche factor x size factor. Low and high use ₹0.20 and ₹0.40. Smallest: ₹5,000.','Long-video views use YouTube\'s older counting, from before 24 August 2026.','The season extra and any other extras are then added on top.','Fame: only S+ creators (50 lakh+ subscribers) pay a fame extra of 10% to 50%, set by a score from 0 to 100. See the Fame tab.','Instagram: an optional extra Reel, only for S+, S and A creators with a confirmed Instagram account. It is never included in the YouTube price.','',
'Please keep in mind','No price here is a real quote. Real creators may ask for more: guides that price by subscribers come out about 6x higher for the typical creator.','Only the Diwali extra and the gaming IPL and New Year extras come from published figures. The other seasons are estimates.','290 of the 1,188 creators have fewer than 10 settled Shorts since April 2025, so they have no Shorts price.','The size factor comes from long-video deals, so using it for Shorts and Reels is an assumption.','The 10% to 50% fame range comes from one Indian calculator that gives no source. The score itself is our own formula.','We have no Instagram view counts. Reel prices assume 10% of followers watch (5% low, 15% high) and are the least certain numbers here.','Changing numbers here updates the Calculator and the season prices on each niche tab only.']
for i,t in enumerate(T,17):o[f'A{i}']=t;o[f'A{i}'].font=Font(name=A,size=11,bold=t in('What the video types mean','How a price is worked out','Please keep in mind'))
# season table (long), used by calculator and niche tabs
S=R[(R.channel_size=='All sizes')&(R.video_type=='Segment')][['niche','season','months','season_extra_low','season_extra','season_extra_high','season_evidence']].reset_index(drop=True)
ses=S.rename(columns=dict(niche='Niche',season='Season',months='Months',season_extra_low='Low',season_extra='Usual',season_extra_high='High',season_evidence='Evidence'))
tab('Season extras',ses,'Season extras for every niche','Added on top of the normal price. Use one season at a time. Sources are in the first review sheet, tab Occasions.',[28,36,18,10,10,10,20],(),('Low','Usual','High'))
sr={(a,b):i for i,(a,b) in enumerate(zip(S.niche,S.season),5)}
tabs=[]
for n in NI:
    t=n.split(' and ')[0] if n!='Entertainment and comedy' else 'Comedy';s=W.create_sheet(t);tabs.append(t);s.sheet_view.showGridLines=False
    title(s,'A1',n,f"Simulated prices. S+ rows include the fame extra. Niche factor {M0['niche_factor'][n]:.2f} (food, travel and lifestyle average 1.0).");title(s,'A4','Normal weeks, by channel size',size=12)
    line(s,5,['Channel size','Subscribers','Creators']+[f'{v}: {k}' for v in VT for k in('from','typical','to')],True);s.row_dimensions[5].height=44
    q=N0[N0.niche==n]
    for i,z in enumerate(['All sizes','C','B','A','S','S+'],6):
        g=q[q.channel_size==z].set_index('video_type');few=' *' if len(g) and g.loc['Segment','creators']<8 else ''
        line(s,i,[z+few,g.subscribers.iloc[0],g.loc['Segment','creators']]+[g.loc[v,PT+k] if v in g.index else None for v in VT for k in('from','typical','to')],fm={j:RS for j in range(4,16)},bold=(1,5,8,11,14))
    s['A12']='* fewer than 8 creators, so rough. Some of these creators have no Shorts price.';s['A12'].font=Font(name=A,italic=True,size=9)
    title(s,'A14','Seasons: extra cost and typical price, all sizes',size=12);line(s,15,['Season','Months','Evidence','Extra: low','Extra: usual','Extra: high']+[v+': typical' for v in VT],True);s.row_dimensions[15].height=44
    for i,z in enumerate(M0['seasons'],16):
        k=sr[n,z];line(s,i,[z,S.months[k-5],S.season_evidence[k-5]]+[f"='Season extras'!{c}{k}" for c in 'DEF']+[f'=ROUND({c}$6*(1+$E{i}),-2)' for c in('E','H','K','N')],fm={4:'0%',5:'0%',6:'0%',**{j:RS for j in range(7,11)}},bold=(1,))
    s.column_dimensions['A'].width=34;s.column_dimensions['B'].width=19;s.column_dimensions['C'].width=18
    for j in range(4,16):s.column_dimensions[L(j)].width=12.5
    s.freeze_panes='B1'
EX=pd.read_csv(f"{paths.work('pricing/v1')}other_extras.csv").rename(columns=dict(extra='Extra',low='Low',usual='Usual',high='High',evidence='Evidence',note='Note',source='Source'))
tab('Other extras',EX,'Other extra costs','Share of the creator fee. GST is added on top of everything else.',[42,9,9,9,22,60,50],(),('Low','Usual','High'),(),('Source',))
# calculator
s=W.create_sheet('Calculator');s.sheet_view.showGridLines=False
for c,k in zip('ABCDE',(46,34,16,16,16)):s.column_dimensions[c].width=k
def put(a,v,b=False,fmt=None,fill=None,col='000000'):
    s[a]=v;s[a].font=Font(name=A,bold=b,size=11,color=col);s[a].alignment=Alignment(wrap_text=True,vertical='top')
    if fmt:s[a].number_format=fmt
    if fill:s[a].fill=fill
put('A1','Price one deal',True);put('A3','Low uses every low number together, and high every high number, so the real range is likely narrower.');put('A2','Change the yellow cells. For a YouTube Short, enter usual Shorts views.')
inp=[('Niche','Tech'),('Video type','Full video'),('Usual views (long videos: old counting)',500000),('Season','Diwali'),('No rival brands for 30 days','No'),('Using the video in your own ads, 30 days','No'),('Rush delivery (under 2 to 7 days)','No'),('Add 18% GST','No'),('Fame score, 0 to 100 (S+ only, else blank)',None),('Instagram followers for a Reel (S+, S or A only, else blank)',None)]
for i,(a,b) in enumerate(inp,4):put(f'A{i}',a);put(f'B{i}',b,False,'#,##0' if i==6 else None,Y,'0000FF')
put('A26','Numbers used',True);put('A27','Niche',True);put('B27','Factor',True)
for i,n in enumerate(NI,28):put(f'A{i}',n);put(f'B{i}',M0['niche_factor'][n],False,'0.00',None,'0000FF')
put('A39','Video type',True)
for j,h in enumerate(('₹ per view: low','₹ per view: usual','₹ per view: high')):put(f'{"CDE"[j]}39',h,True)
put('B39','Smallest fee before type factor',True);ty=M0['video_types'];kk=['short_mention','segment','full_video','youtube_short']
for i,(v,k) in enumerate(zip(VT,kk),40):
    w='youtube_short' if k=='youtube_short' else 'long';put(f'A{i}',v);put(f'B{i}',M0['smallest_fee'][w],False,RS,None,'0000FF')
    for j in range(3):put(f'{"CDE"[j]}{i}',M0['rupees_per_view'][w][j],False,'0.00',None,'0000FF');put(f'{"CDE"[j]}{i+6}',ty[k][j],False,'0.00',None,'0000FF')
    put(f'A{i+6}',v)
put('A45','Type factor',True)
for j,h in enumerate(('Low','Usual','High')):put(f'{"CDE"[j]}45',h,True)
put('A51','Size factor: views',True);put('B51','Factor',True)
for i,(a,b) in enumerate(M0['size_factor'],52):put(f'A{i}',a,False,'#,##0',None,'0000FF');put(f'B{i}',b,False,'0.000',None,'0000FF')
v='MIN(MAX(B6,A52),A55)';sg=lambda a:f'EXP(LN(B{a})+(LN({v})-LN(A{a}))/(LN(A{a+1})-LN(A{a}))*(LN(B{a+1})-LN(B{a})))'
put('A24','Niche factor');put('B24','=INDEX(B28:B37,MATCH(B4,A28:A37,0))',False,'0.00');put('A25','Size factor');put('B25',f'=IF({v}<=A53,{sg(52)},IF({v}<=A54,{sg(53)},{sg(54)}))',False,'0.000')
e=4+len(S)
IA=M0['instagram_addon'];put('A57','Instagram Reel',True)
for i,(t,k) in enumerate((('Share of followers who watch','view_share'),('₹ per view','rupees_per_view')),58):
    put(f'A{i}',t);[put(f'{"CDE"[j]}{i}',IA[k][j],False,'0%' if i==58 else '0.00',None,'0000FF') for j in range(3)]
put('A60','Smallest Reel fee');put('B60',IA['smallest_fee'],False,RS,None,'0000FF');put('A61','Fame extra at score 0 and 100');put('C61',.10,False,'0%',None,'0000FF');put('E61',.50,False,'0%',None,'0000FF')
iv='MIN(MAX(B13*D58,A52),A55)';ig=lambda a:sg(a).replace(v,iv);put('A62','Reel size factor');put('B62',f'=IF(B13="",1,IF({iv}<=A53,{ig(52)},IF({iv}<=A54,{ig(53)},{ig(54)})))',False,'0.000')
for j,h in enumerate(('Low','Usual','High')):
    c='CDE'[j];sc='DEF'[j];ec='BCD'[j];put(f'{c}16',h,True);put(f'{c}17',f'=MAX(B6*INDEX({c}40:{c}43,MATCH(B5,A40:A43,0))*B24*B25,INDEX(B40:B43,MATCH(B5,A40:A43,0)))*INDEX({c}46:{c}49,MATCH(B5,A46:A49,0))',False,RS)
    put(f'{c}18','=IF(B12="",0,'+('C61','C61+(E61-C61)*B12/100','E61')[j]+')',False,'0%')
    put(f'{c}19',f"=SUMIFS('Season extras'!{sc}5:{sc}{e},'Season extras'!A5:A{e},B4,'Season extras'!B5:B{e},B7)",False,'0%',None,'008000')
    put(f'{c}20',f"=IF(B8=\"Yes\",'Other extras'!{ec}5,0)+IF(B9=\"Yes\",'Other extras'!{ec}7,0)+IF(B10=\"Yes\",'Other extras'!{ec}8,0)",False,'0%',None,'008000')
    put(f'{c}21',f"=ROUND({c}17*(1+{c}18)*(1+{c}19+{c}20)*IF(B11=\"Yes\",1+'Other extras'!{ec}10,1),-2)",True,RS,Gy)
    put(f'{c}22',f'=IF(B13="",0,ROUND(MAX(B13*{c}58*{c}59*B24*B62,B60)*IF(B11="Yes",1+\'Other extras\'!{ec}10,1),-2))',False,RS)
    put(f'{c}23',f'={c}21+{c}22',True,RS,Gy)
for r,t in((17,'Price in a normal week'),(18,'Fame extra'),(19,'Season extra'),(20,'Other extras'),(21,'YouTube deal price'),(22,'Instagram Reel add-on'),(23,'Total')):put(f'A{r}',t,r in(21,23))
for ref,cell in(('=$A$28:$A$37','B4'),('=$A$40:$A$43','B5'),(f"='Season extras'!$B$5:$B${4+len(M0['seasons'])}",'B7'),('"Yes,No"','B8:B11')):
    d=DataValidation(type='list',formula1=ref,allow_blank=False);s.add_data_validation(d);d.add(cell)
NM2={**NM,**{f'youtube_short_{a}':f'YouTube Short: {b}' for a,b in(('from','from'),('typical','typical'),('to','to'),('low','low'),('usual','usual'),('high','high'))},**{f'short_mention_{a}':f'Short mention: {a}' for a in('low','usual','high')},'tier':'Size','usual_shorts_views':'Usual Shorts views','instagram_followers':'Instagram followers (S+, S and A)','fame_tag':'Fame tag','fame_score':'Fame score','fame_extra':'Fame extra','instagram_reel_low':'Instagram Reel add-on: low','instagram_reel_usual':'Instagram Reel add-on: usual','instagram_reel_high':'Instagram Reel add-on: high','short_creators':'Creators with Shorts'}
mon=lambda d:[NM2.get(c,c) for c in d if any(c.startswith(p) for p in('mention_','short_mention_','segment_','full_video_','youtube_short_','instagram_reel_'))]
B=B.drop(columns=['examples']);B=B[[c for c in B if c not in('busy_times','few_creators')]+['busy_times','few_creators']]
tab('Subtopics',B.rename(columns=NM2),'Prices for the 49 subtopics','Simulated, normal weeks. Rows with fewer than 8 creators are rough. A creator can appear in more than one subtopic.',[24,30,20,9,10,13]+[13]*13+[42,12],mon(B),(),('Typical usual views',))
FM=C[C.tier=='S+'].sort_values('fame_score',ascending=False)[['creator_id','niche','subscribers','instagram_followers','fame_tag','fame_score','fame_extra','segment_usual','full_video_usual','youtube_short_usual','instagram_reel_usual']]
tab('Fame',FM.rename(columns=NM2),'Fame tag and score, S+ creators only','Score 0 = 50 lakh subscribers, 100 = 5 crore, on a scale where each doubling counts the same. A confirmed Instagram following adds up to 20 points. The extra runs from 10% to 50%. Low prices use 10%, high prices 50%. Blank Instagram = not confirmed, so no points and no Reel price.',[11,26,14,16,11,10,10,14,14,14,14],mon(FM),('Fame extra',),('Subscribers','Instagram followers (S+, S and A)','Fame score'))
tab('Creators',C.rename(columns=NM2),'Prices for our 1,188 creators, biggest first','Simulated, normal weeks. S+ prices include the fame extra. Instagram is an optional add-on, not included. Internal ids only. Private: do not publish.',[11,26,8,13,14,14,14,11,10,10],mon(C),('Fame extra',),('Subscribers','Usual views (old counting)','Usual Shorts views','Instagram followers (S+, S and A)'))
W._sheets=[W[n] for n in['Overview']+tabs+['Fame','Subtopics','Season extras','Other extras','Calculator','Creators']]
for x in W:x.page_setup.orientation='landscape';x.page_setup.fitToWidth=1;x.page_setup.fitToHeight=0;x.sheet_properties.pageSetUpPr.fitToPage=True
W.save('creator_prices_v3.xlsx')
