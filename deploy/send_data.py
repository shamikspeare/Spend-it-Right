"""Sends the private data from this laptop straight to the hosted backend. Run it once: python3 deploy/send_data.py https://your-backend.up.railway.app
It goes over https to your own service only, never through GitHub. If the internet drops, run it again and it goes on from there."""
import getpass,gzip,hashlib,json,os,sys,tarfile,tempfile,time,urllib.error,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'data';PIECE=8_000_000
NEEDED=['private/live','private/creator_lists/creators_india.csv']  # only what the running app reads
def pack(to):
    def plain(t):t.uid=t.gid=0;t.uname=t.gname='';t.mtime=0;return None if '__pycache__' in t.name else t
    with to.open('wb') as raw,gzip.GzipFile('','wb',5,raw,mtime=0) as g,tarfile.open(fileobj=g,mode='w') as t:
        for p in NEEDED:
            for f in sorted(x for x in [DATA/p,*(DATA/p).rglob('*')] if x.is_file()):t.add(f,f.relative_to(DATA).as_posix(),filter=plain)
def call(url,password,data=None,tries=5,**h):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,data=data,headers={'X-Upload-Password':password,'User-Agent':'spend-it-right',**h}),timeout=180) as r:return r.status,json.load(r)
        except urllib.error.HTTPError as e:
            try:d=json.loads(e.read())
            except ValueError:d={}
            if e.code<500 or i==tries-1:return e.code,d
        except OSError as e:
            if i==tries-1:sys.exit(f'Could not reach the backend ({e}). Check the internet and run this again.')
        time.sleep(3)
def main():
    if len(sys.argv)!=2:sys.exit('Use it like this: python3 deploy/send_data.py https://your-backend.up.railway.app')
    url=sys.argv[1].strip().rstrip('/')
    if '://' not in url:url='https://'+url
    if not url.startswith('https://') and '://localhost' not in url and '://127.0.0.1' not in url:sys.exit('The address must start with https:// so the data stays private on the way.')
    for p in NEEDED:
        if not(DATA/p).exists():sys.exit(f'data/{p} is missing on this laptop.')
    code,d=call(url+'/api/health','')
    if code==200 and d.get('ok'):return print('The backend already has the data and is running. Nothing to send.')
    if d.get('waiting_for')!='data':sys.exit(f'The backend is not ready yet (it answered {code}). Wait until Railway says the deploy is active, then run this again.')
    password=(os.environ.get('UPLOAD_PASSWORD') or getpass.getpass('Upload password (the UPLOAD_PASSWORD you set on Railway; it stays hidden as you type): ')).strip()
    code,d=call(url+'/upload',password)
    if code!=200:sys.exit('The backend said no: '+d.get('error',str(code)))
    with tempfile.TemporaryDirectory() as t:
        f=Path(t)/'data.tar.gz';print('Packing the data...');pack(f);size=f.stat().st_size;at=d['have'] if d['have']<=size else 0
        with f.open('rb') as x:
            while at<size:
                x.seek(at);code,d=call(url+'/upload',password,x.read(PIECE),**{'X-Start':str(at),'Content-Type':'application/octet-stream'})
                if code==409 and 'have' in d and d['have']<=size:at=d['have'];continue
                if code!=200:sys.exit(f'\nStopped: {d.get("error",code)}. Run this again.')
                at=d['have'];print(f'\rSent {at/1e6:.0f} of {size/1e6:.0f} MB',end='',flush=True)
            x.seek(0);sha=hashlib.file_digest(x,'sha256').hexdigest()
        print('\nChecking...');code,d=call(url+'/upload/done',password,b'',tries=1,**{'X-Sha256':sha})
        if code!=200:sys.exit(f'Stopped: {d.get("error",code)}. Run this again.')
    print('Sent. The co-pilot is starting...')
    for _ in range(40):
        time.sleep(3)
        try:
            with urllib.request.urlopen(url+'/api/health',timeout=20) as r:live=json.load(r).get('ok')
        except (OSError,ValueError):continue  # it is between the upload address and the co-pilot
        if live:return print('The backend is live. Now put its address in Vercel as API_URL.')
    print('It is taking longer than usual. Look at the log on Railway.')
if __name__=='__main__':main()
