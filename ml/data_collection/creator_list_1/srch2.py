import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
paths.enter('collect',__file__)
exec(open(paths.near(__file__)+'srch.py').read().split("if __name__")[0])
Q=[('PO','hi','political analysis hindi'),('PO','hi','चुनाव विश्लेषण'),('PO','te','రాజకీయ విశ్లేషణ'),('PO','bn','রাজনীতি বিশ্লেষণ'),('PO','mr','राजकारण विश्लेषण'),
('HE','hi','योग घर पर'),('HE','hi','diet plan hindi'),('HE','ta','உடல் எடை குறைக்க'),('HE','ml','ആരോഗ്യം ടിപ്സ്'),
('FO','hi','street food india vlog'),('FO','te','వంటలు'),('FO','bn','রান্না রেসিপি'),
('ED','hi','UPSC preparation strategy'),('ED','hi','विज्ञान रोचक तथ्य'),('ED','ta','அறிவியல் விளக்கம்'),
('BE','hi','skincare routine hindi'),('BE','hi','fashion haul india'),('BE','ta','makeup tutorial tamil'),
('FI','hi','personal finance hindi'),('FI','ta','பங்குச் சந்தை'),('TR','ta','travel vlog tamil'),('TR','bn','ভ্রমণ ভ্লগ')]
try: run(Q)
except SystemExit as e: print('STOP',e)
