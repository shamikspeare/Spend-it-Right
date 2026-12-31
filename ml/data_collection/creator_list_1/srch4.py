import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
import sys
exec(open(paths.near(__file__)+'srch.py').read().split("if __name__")[0])
B4={'ED':['class 10 science explained hindi','general knowledge hindi facts','biology explained hindi','space universe hindi','geography explained hindi','maths tricks hindi','english speaking course hindi','tamil general knowledge','telugu history explained','kannada education','marathi education video','gujarati education'],
'PO':['political satire hindi','loksabha debate analysis','indian politics explained','bihar politics analysis','up politics analysis hindi','tamil politics','kerala politics analysis','west bengal politics analysis','maharashtra politics marathi'],
'BE':['saree draping','bridal makeup tutorial','skincare products review hindi','hairstyle tutorial indian','nail art tutorial india','beauty tips telugu','fashion tamil','kurti haul','men grooming tips hindi'],
'FO':['village cooking hindi','biryani recipe','tiffin recipes','food vlog hindi','street food telugu','gujarati recipe','punjabi recipe','south indian breakfast recipe','baking recipe hindi'],
'TR':['travel vlog india budget','bike ride vlog india','travel vlog telugu','kannada travel vlog','travel vlog marathi','international travel vlog hindi','himachal trip vlog','kerala travel vlog'],
'FI':['stock market for beginners hindi','credit card tips hindi','income tax explained hindi','startup story hindi','real estate investment india','trading strategy hindi','share market tamil','money saving tips hindi'],
'HE':['yoga for beginners','weight gain diet hindi','pcos diet hindi','fitness motivation hindi','gym diet plan indian','tamil yoga','kannada health tips','doctor explains hindi'],
'LI':['family vlog telugu','couple vlog hindi','village life vlog','daily routine vlog hindi','tamil family vlog'],
'TE':['mobile review hindi','laptop buying guide hindi','tech news hindi','ai tools hindi','coding tutorial hindi','telugu tech','malayalam tech review'],
'GA':['bgmi live hindi','minecraft hindi','free fire hindi','gta 5 hindi gameplay','tamil gaming']}
lang={'tamil':'ta','telugu':'te','kannada':'kn','marathi':'mr','gujarati':'gu','malayalam':'ml','punjabi':'pa','bengal':'bn','kerala':'ml'}
Q=[]
for n,qs in B4.items():
    for t in qs: Q.append((n,next((v for k,v in lang.items() if k in t),'hi'),t))
a,b=int(sys.argv[1]),int(sys.argv[2])
try: run(Q[a:b])
except SystemExit as e: print('STOP',e)
print('total queries',len(Q))
