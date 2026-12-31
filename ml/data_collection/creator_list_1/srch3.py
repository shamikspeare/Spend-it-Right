import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
exec(open(paths.near(__file__)+'srch.py').read().split("if __name__")[0])
Q=[('PO','hi','hindi news analysis independent journalist'),('PO','hi','सरकार की नीति विश्लेषण'),('PO','ml','രാഷ്ട്രീയ വിശകലനം'),('PO','kn','ರಾಜಕೀಯ ವಿಶ್ಲೇಷಣೆ'),('PO','ta','tamil political debate analysis'),
('HE','hi','home workout hindi'),('HE','hi','ayurveda health tips hindi'),('HE','te','telugu fitness workout'),('HE','mr','आरोग्य टिप्स मराठी'),('HE','bn','স্বাস্থ্য টিপস'),
('ED','hi','physics explained hindi'),('ED','hi','history documentary hindi'),('ED','te','telugu science explained'),('ED','bn','বিজ্ঞান ব্যাখ্যা'),('ED','ml','malayalam science explained'),
('BE','hi','hair care tips hindi'),('BE','ml','makeup malayalam'),('BE','bn','মেকআপ টিউটোরিয়াল'),('BE','hi','mens fashion hindi'),
('FO','hi','indian recipe easy hindi'),('FO','ml','malayalam cooking recipe'),('FO','kn','kannada cooking recipe'),('FO','mr','मराठी रेसिपी'),
('FI','hi','mutual fund sip hindi'),('FI','te','telugu stock market'),('FI','hi','business case study hindi'),
('TE','ta','tamil tech review'),('TE','bn','bangla tech review'),('LI','hi','hindi daily vlog family'),('TR','ml','malayalam travel vlog')]
try: run(Q)
except SystemExit as e: print('STOP',e)
