import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('pricing',__file__)
from prices import *
from openpyxl import Workbook;from openpyxl.styles import Font,PatternFill,Alignment,Border,Side;from openpyxl.utils import get_column_letter as L;from openpyxl.worksheet.datavalidation import DataValidation
W=Workbook();A='Arial';H=PatternFill('solid',fgColor='1F3D2B');Y=PatternFill('solid',fgColor='FFFF99');Gy=PatternFill('solid',fgColor='EEF3EA');RS='[$₹-4009]#,##0';thin=Side(style='thin',color='D0D0D0')
def tab(name,df,title,note,widths,money=(),pct=(),num=(),links=()):
    s=W.create_sheet(name);s['A1']=title;s['A1'].font=Font(name=A,bold=True,size=14);s['A2']=note;s['A2'].font=Font(name=A,size=10,italic=True);s['A2'].alignment=Alignment(wrap_text=True,vertical='top');s.merge_cells(start_row=2,start_column=1,end_row=2,end_column=min(len(df.columns),9));s.row_dimensions[2].height=48
    for j,c in enumerate(df.columns,1):
        x=s.cell(4,j,c);x.font=Font(name=A,bold=True,color='FFFFFF',size=10);x.fill=H;x.alignment=Alignment(wrap_text=True,vertical='center',horizontal='center');s.column_dimensions[L(j)].width=widths[j-1] if j<=len(widths) else 13
    s.row_dimensions[4].height=44
    for i,r in enumerate(df.itertuples(index=False),5):
        for j,v in enumerate(r,1):
            c=df.columns[j-1]
            if v is None or (isinstance(v,float) and np.isnan(v)):v=None
            elif isinstance(v,np.generic):v=v.item()
            x=s.cell(i,j,v);x.font=Font(name=A,size=10);x.border=Border(bottom=thin);x.alignment=Alignment(wrap_text=isinstance(v,str),vertical='top')
            if c in money:x.number_format=RS
            elif c in pct:x.number_format='0%'
            elif c in num:x.number_format='#,##0'
            if c in links and v:x.hyperlink=v;x.font=Font(name=A,size=10,color='0563C1',underline='single')
    s.freeze_panes=s.cell(5,3);s.auto_filter.ref=f'A4:{L(len(df.columns))}{4+len(df)}';s.sheet_view.showGridLines=False;return s
PR={}
for f,t in(('mention','Short mention'),('segment','Segment'),('full_video','Full video')):
    PR.update({f+'_from':t+': from',f+'_typical':t+': typical',f+'_to':t+': to',f+'_low':t+': low',f+'_usual':t+': usual',f+'_high':t+': high'})
NM={**PR,'niche':'Niche','channel_size':'Size','subscribers':'Subscribers','niche_factor':'Niche factor','creators':'Creators','typical_usual_views':'Typical usual views','few_creators':'Fewer than 8 creators','sector':'Sector','subtopic':'Subtopic','examples':'Examples','price_group':'Priced as','price_factor':'Price factor','busy_times':'Busy times (our suggestion)','creator_id':'Creator','usual_views_old_counting':'Usual views (old counting)','rate_per_view':'₹ per view (segment)','at_minimum_fee':'At minimum fee'}
M=list(PR.values());R=lambda f:pd.read_csv(f)
N=R('niche_prices.csv');B=R('subtopic_prices.csv').drop(columns=['examples']);O=R('occasion_extras.csv');X=R('other_extras.csv');K=R('published_rate_cards.csv');C=R('creator_prices.csv');C['at_minimum_fee']=np.where(C.at_minimum_fee,'yes','')
w=W.active;w.title='Start here'
T=[('Creator prices: simulated, for review',1),('All prices are simulated from published guides and agency quotes. None are real quotes from these creators.',0),('',0),('How a price is worked out',1),('Segment price = usual views x ₹0.70 per view x niche factor x size factor. Smallest fee: ₹8,000.',0),('Usual views = middle value of the last 10 settled long videos, on YouTube\'s older counting (before 24 August 2026).',0),('Low and high use ₹0.50 and ₹1.20 per view instead of ₹0.70.',0),('Short mention (15 to 30 seconds) = 0.7x a segment. Segment = 60 to 90 seconds. Full video = 2x a segment.',0),('Larger channels cost less per view, following 7,239 sold deals with a views projection (ThoughtLeaders).',0),('',0),('The tabs',1),('Niche prices: 10 niches, each split by channel size. "From" and "to" cover the middle half of creators.',0),('Subtopic prices: the 49 subtopics from Trend Scout, using creators with at least 20% of last year\'s videos in that subtopic.',0),('Occasions: Diwali, IPL and others, marked Published or Estimate.',0),('Other extras: exclusivity, ad rights, rush, agency fee, GST.',0),('Calculator: change the yellow cells to price one deal.',0),('Creator prices: 1,188 creators. Published rate cards: what the guides say by subscribers. Niche evidence: how the factors were set.',0),('',0),('Please check these',1),('Guides that price by subscribers are about 6x higher than these prices for the typical creator. See Published rate cards.',0),('Only Diwali and IPL have published price rises. The other occasions are our estimates.',0),('The short mention ratio rests on one guide, and our low and high ends are assumptions.',0),('The niche factors combine six sources that disagree. Travel rests on only two, and food, gaming, health, education and entertainment on three.',0),('Changing a number in this workbook updates only the Calculator, not the other tabs.',0)]
for i,(t,h) in enumerate(T,1):x=w.cell(i,1,t);x.font=Font(name=A,bold=bool(h),size=14 if i==1 else 11);x.alignment=Alignment(wrap_text=True,vertical='top')
w.column_dimensions['A'].width=115;w.sheet_view.showGridLines=False
tab('Niche prices',N.rename(columns=NM),'Prices by niche and channel size','Simulated. From and to = middle half of our creators; typical = the middle creator. Sizes: C 60K-1L, B 1L-5L, A 5L-10L, S 10L-50L, S+ 50L+ subscribers.',[26,10,13,9,10,13],M,(),('Typical usual views',))
tab('Subtopic prices',B.rename(columns=NM),'Prices by subtopic','Simulated. Rows with fewer than 8 creators are rough. A creator can appear in more than one subtopic. Busy times are our suggestion.',[24,30,20,9,10,13]+[13]*9+[42,12],M,(),('Typical usual views',))
occ=O.rename(columns=dict(occasion='Occasion',months='Months',applies_to='Applies to',low='Low',usual='Usual',high='High',evidence='Evidence',note='Note',source='Source'))
tab('Occasions',occ,'Extra cost by occasion','Added to the normal price. Use only one occasion at a time. Estimates scaled from Meta ad costs: Diwali ads rise about 145% and creators about 27%, so other festivals use the same share.',[34,18,30,9,9,9,12,60,50],(),('Low','Usual','High'),(),('Source',))
ext=X.rename(columns=dict(extra='Extra',low='Low',usual='Usual',high='High',evidence='Evidence',note='Note',source='Source'))
tab('Other extras',ext,'Other extra costs','Share of the creator fee. GST is added on top of everything else.',[42,9,9,9,22,60,50],(),('Low','Usual','High'),(),('Source',))
# evidence + calculator tables
s=W.create_sheet('Calculator');s.sheet_view.showGridLines=False
for c,k in zip('ABCDE',(44,30,16,16,16)):s.column_dimensions[c].width=k
def put(a,v,b=False,fmt=None,fill=None,col='000000'):
    s[a]=v;s[a].font=Font(name=A,bold=b,size=11,color=col);s[a].alignment=Alignment(wrap_text=True,vertical='top')
    if fmt:s[a].number_format=fmt
    if fill:s[a].fill=fill
put('A1','Price one deal',True);put('A2','Change the yellow cells. Everything else is worked out. Example: a tech creator, full video at Diwali.')
inp=[('Niche','Tech'),('Usual views (old counting)',500000),('Format','Full video'),('Occasion','Diwali (peak 2 to 3 weeks)'),('No rival brands for 30 days','No'),('Using the video in your own ads, 30 days','No'),('Rush delivery (under 2 to 7 days)','No'),('Add 18% GST','No')]
for i,(a,b) in enumerate(inp,4):put(f'A{i}',a);put(f'B{i}',b,False,'#,##0' if i==5 else None,Y,'0000FF')
g=30;put(f'A{g-1}','Numbers used (edit here to test other assumptions)',True)
nk=[n for n in F if n[0]!='~'];lab={'~Software':'Software and AI','~Automotive':'Vehicles','~Home':'Home','~Parenting':'Parenting','~Sports':'Sports','~News':'News'}
put(f'A{g}','Niche',True);put(f'B{g}','Factor',True);ns=g+1
for i,n in enumerate(nk+[x for x in F if x[0]=='~'],ns):put(f'A{i}',lab.get(n,n));put(f'B{i}',round(F[n],2),False,'0.00',None,'0000FF')
ne=ns+len(F)-1;q=ne+2;put(f'A{q}','Per view and format',True)
for j,h in enumerate(('Low','Usual','High')):put(f'{"CDE"[j]}{q}',h,True)
for i,(n,v) in enumerate([('₹ per view',(LOW,MID,HIGH)),('Short mention',(.5,.7,.8)),('Segment',(1,1,1)),('Full video',(1.33,2,2))],q+1):
    put(f'A{i}',n);[put(f'{"CDE"[j]}{i}',v[j],False,'0.00',None,'0000FF') for j in range(3)]
z=q+6;put(f'A{z}','Size factor (views, factor)',True)
for i,(v,k) in enumerate(((20000,37/22),(87000,1),(275000,16/22),(850000,14/22)),z+1):put(f'A{i}',v,False,'#,##0',None,'0000FF');put(f'B{i}',round(k,3),False,'0.000',None,'0000FF')
put(f'A{z+6}','Smallest segment fee');put(f'B{z+6}',FLOOR,False,RS,None,'0000FF')
v=f'MIN(MAX(B5,A{z+1}),A{z+4})';seg=lambda a:f'EXP(LN(B{a})+(LN({v})-LN(A{a}))/(LN(A{a+1})-LN(A{a}))*(LN(B{a+1})-LN(B{a})))'
put('A13','Niche factor');put('B13',f'=INDEX(B{ns}:B{ne},MATCH(B4,A{ns}:A{ne},0))',False,'0.00')
put('A14','Size factor');put('B14',f'=IF({v}<=A{z+2},{seg(z+1)},IF({v}<=A{z+3},{seg(z+2)},{seg(z+3)}))',False,'0.000')
for j,h in enumerate(('Low','Usual','High')):
    c='CDE'[j];oc='DEF'[j];ec='BCD'[j];put(f'{c}16',h,True)
    put(f'{c}17',f'=MAX(B5*{c}{q+1}*B13*B14,B{z+6})*INDEX({c}{q+2}:{c}{q+4},MATCH(B6,A{q+2}:A{q+4},0))',False,RS)
    put(f'{c}18',f"=INDEX(Occasions!{oc}5:{oc}{4+len(O)},MATCH(B7,Occasions!A5:A{4+len(O)},0))",False,'0%',None,'008000')
    put(f'{c}19',f"=IF(B8=\"Yes\",'Other extras'!{ec}5,0)+IF(B9=\"Yes\",'Other extras'!{ec}7,0)+IF(B10=\"Yes\",'Other extras'!{ec}8,0)",False,'0%',None,'008000')
    put(f'{c}20',f"=ROUND({c}17*(1+{c}18+{c}19)*IF(B11=\"Yes\",1+'Other extras'!{ec}10,1),-2)",True,RS,Gy)
for r,t in((17,'Price in a normal week'),(18,'Occasion extra'),(19,'Other extras'),(20,'Deal price')):put(f'A{r}',t,r==20)
put('A22','Low uses every low number together, and high every high number, so the real range is likely narrower.')
for ref,cell in((f'$A${ns}:$A${ne}','B4'),(f'$A${q+2}:$A${q+4}','B6'),(f'Occasions!$A$5:$A${4+len(O)}','B7'),('"Yes,No"','B8:B11')):
    d=DataValidation(type='list',formula1=ref if ref[0]=='"' else '='+ref,allow_blank=False);s.add_data_validation(d);d.add(cell)
tab('Creator prices',C.rename(columns=NM),'Prices for our 1,188 creators','Simulated, normal weeks, no extras. Creators are listed by our internal id only. Private: do not publish.',[11,26,8,13,14,12,11],M,(),('Subscribers','Usual views (old counting)'))
tab('Published rate cards',K.rename(columns=dict(subscribers='Subscribers',segment_low='Segment: from',segment_high='Segment: to',full_video_low='Full video: from',full_video_high='Full video: to',source='Guide',link='Link')),'What guides say, by subscriber count','Not used in our prices. 86% of our creators come out below the upGrowth range for their size, mostly because their videos get few views for their subscribers. The AOG gaming figures are closer to ours.',[14,15,15,15,15,22,60],('Segment: from','Segment: to','Full video: from','Full video: to'),(),(),('Link',))
lk={'zapplr':'https://zapplrmedia.com/blog/indian-creator-pricing-benchmark-2026','identitykit':'https://www.identitykit.in/blog/influencer-rate-card-india-2026','trueai':'https://trueaicalculator.com/social/youtube-sponsorship-rate-calculator-india/','upgrowth':'https://upgrowth.in/influencer-marketing-pricing-india-2026/','kofluence':'https://ballistic.media/insights/influencer-marketing-cost-india','thoughtleaders':'https://www.thoughtleaders.io/blog/youtube-sponsorship-cpm-by-category'}
sn={'zapplr':'Zapplr (India, agency)','identitykit':'IdentityKit (India, guide)','trueai':'TrueAI Calculator (India, unsourced)','upgrowth':'upGrowth (India, agency estimates)','kofluence':'Kofluence, quoted by Ballistic (India)','thoughtleaders':'ThoughtLeaders (9,098 sold deals, not India-specific)'}
oth=[('₹0.70 base, ₹0.50 to ₹1.20 range','PayoutSetu (illustrative)','https://payoutsetu.com/blog/how-to-quote-creator-deals-pricing-benchmarks'),('Size factor: price per 1,000 views by projected views','ThoughtLeaders',lk['thoughtleaders']),('Full video 2.0x listed, 1.33x in past deals','ThoughtLeaders','https://www.thoughtleaders.io/sponsorship-glossary/integration-vs-dedicated-video'),('30-second mention costs 20-30% less than a segment','InfluencerFee (US creators)','https://influencerfee.com/blog/youtube-sponsored-video-cost/'),('Price on engaged views, not the new public count','BuzzInContent','https://www.buzzincontent.com/insight/youtubes-bigger-view-counts-complicate-its-push-for-creator-sponsorships-in-india-12935694')]
ev=pd.DataFrame([(lab.get(n,n),sn[a],x,lk[a]) for a,d in S.items() for n,x in d.items()]+[(a,b,None,c) for a,b,c in oth],columns=['Niche or number','Source','Value on that source\'s own scale','Link'])
tab('Niche evidence',ev,'Where the numbers come from','Each source uses its own scale, so they were fitted together and then set so food, travel and lifestyle average 1.0. Beauty, health and comedy rest on few deals in ThoughtLeaders.',[46,46,18,80],(),(),(),('Link',))
W._sheets=[W[n] for n in('Start here','Niche prices','Subtopic prices','Occasions','Other extras','Calculator','Creator prices','Published rate cards','Niche evidence')]
for x in W:x.page_setup.orientation='landscape';x.page_setup.fitToWidth=1;x.page_setup.fitToHeight=0;x.sheet_properties.pageSetUpPr.fitToPage=True
W.save('creator_prices_review.xlsx')
