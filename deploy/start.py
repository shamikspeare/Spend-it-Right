"""Starts the co-pilot on a host such as Railway.
First start: no data yet, so it waits for deploy/send_data.py and accepts nothing without UPLOAD_PASSWORD.
Every later start: the data is on the volume, so it goes straight to the co-pilot and the upload address no longer exists."""
import hashlib,hmac,json,os,shutil,sys,tarfile,urllib.request
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
KEEP=Path(os.environ.get('RAILWAY_VOLUME_MOUNT_PATH') or '/data')  # Railway fills this in when a volume is attached
PACK=KEEP/'data.tar.gz';PART=KEEP/'data.tar.gz.part';OPEN=Path('/tmp/spend-it-right-data')
PORT=int(os.environ.get('PORT') or 8000);PASSWORD=os.environ.get('UPLOAD_PASSWORD','').strip();MOST=450_000_000;PIECE=16_000_000
class Waiting(BaseHTTPRequestHandler):
    timeout=120
    def _say(s,code,**d):b=json.dumps(d).encode();s.send_response(code);s.send_header('Content-Type','application/json');s.send_header('Content-Length',str(len(b)));s.send_header('Connection','close');s.end_headers();s.wfile.write(b);s.close_connection=True
    def _known(s):return bool(PASSWORD) and hmac.compare_digest(s.headers.get('X-Upload-Password','').encode(),PASSWORD.encode())
    def do_GET(s):
        if s.path!='/upload':return s._say(503 if s.path!='/api/health' else 200,ok=False,waiting_for='data')
        if not s._known():return s._say(403,error='wrong password' if PASSWORD else 'UPLOAD_PASSWORD is not set on the host')
        s._say(200,have=PART.stat().st_size if PART.exists() else 0)
    def do_POST(s):
        if s.path not in('/upload','/upload/done'):return s._say(404,error='not found')
        if not s._known():return s._say(403,error='wrong password')
        try:n=int(s.headers.get('Content-Length') or 0);at=int(s.headers.get('X-Start') or 0)
        except ValueError:return s._say(400,error='bad numbers')
        if s.path=='/upload/done':
            want=s.headers.get('X-Sha256','')
            if not PART.exists():return s._say(409,error='nothing was sent yet')
            with PART.open('rb') as f:got=hashlib.file_digest(f,'sha256').hexdigest()
            if got!=want:PART.unlink();return s._say(422,error='the file arrived damaged, please send it again')
            PART.replace(PACK);s._say(200,ok=True);s.server.finished=True;return
        have=PART.stat().st_size if PART.exists() else 0
        if at==0 and have:PART.unlink();have=0
        if at!=have:return s._say(409,error='wrong place',have=have)
        if not 0<n<=PIECE or at+n>MOST:return s._say(413,error='too large')
        b=s.rfile.read(n)
        if len(b)!=n:return s._say(400,error='cut off')
        with PART.open('ab') as f:f.write(b)
        s._say(200,have=have+n)
    def log_message(s,*a):pass
def wait_for_data():
    print('No data yet. Run deploy/send_data.py on the laptop.' if PASSWORD else 'No data yet, and UPLOAD_PASSWORD is not set. Set it in the host\'s variables.')
    w=HTTPServer(('0.0.0.0',PORT),Waiting);w.finished=False
    while not w.finished:w.handle_request()
    w.server_close();print('Data received.')
def unpack():
    shutil.rmtree(OPEN,ignore_errors=True);OPEN.mkdir(parents=True)
    with tarfile.open(PACK) as t:t.extractall(OPEN,filter='data')
    chats=KEEP/'chats';chats.mkdir(exist_ok=True);(OPEN/'private'/'chats').symlink_to(chats)  # chats stay on the volume, so a restart keeps them
def check_model():
    """Says in the log if the language model can be reached. Without it the co-pilot still answers, with simple rules."""
    k=os.environ.get('GROQ_API_KEY','').strip()
    if not k:return print('LANGUAGE MODEL: off, GROQ_API_KEY is not set.')
    try:urllib.request.urlopen(urllib.request.Request('https://api.groq.com/openai/v1/models',headers={'Authorization':'Bearer '+k,'User-Agent':'spend-it-right'}),timeout=10);print('LANGUAGE MODEL: Groq answers, all good.')
    except Exception as e:print(f'LANGUAGE MODEL: Groq could NOT be used ({e}). 401 = wrong key. Anything else: the host may be blocking outside addresses.')
if __name__=='__main__':
    KEEP.mkdir(parents=True,exist_ok=True)
    if not PACK.exists():wait_for_data()
    unpack();check_model();os.environ['DATA_DIR']=str(OPEN);os.chdir(ROOT/'backend')
    os.execv(sys.executable,[sys.executable,'-m','uvicorn','app.api.server:app','--host','0.0.0.0','--port',str(PORT)])
