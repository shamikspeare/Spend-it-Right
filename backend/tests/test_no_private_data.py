"""Run before anything is shared: python backend/tests/test_no_private_data.py   (needs git, works before 'git init' too)
Lists every file that git would publish and looks for data files, channel ids, keys, email addresses and fixed laptop paths. On a computer with the private creator list it also looks for the creators' Instagram handles.
It does not know creators' YouTube names, so new notes still need a look by eye."""
import csv,re,subprocess,sys,tempfile
from pathlib import Path
R=Path(__file__).resolve().parents[2]
RX={'channel id':r'\bUC[A-Za-z0-9_-]{22}\b','video link':r'(?:watch\?v=|youtu\.be/)[\w-]{11}','Google key':r'AIza[0-9A-Za-z_-]{30,}','Groq key':r'gsk_[A-Za-z0-9]{20,}','other key':r'\bsk-[A-Za-z0-9_-]{20,}','filled-in key':r'(?m)^[A-Z_]*API_KEY=(?!os\.)[^\s#]+','creator code':r'\bC\d{4,5}\b','fixed path':r'/mnt/project-files|/root/\w|/home/\w','email address':r'[\w.+-]+@[\w-]+\.(?:com|in|org|net)\b'}
DATA=('.csv','.tsv','.pkl','.npy','.npz','.parquet','.gz','.zip','.xlsx','.jsonl','.db','.sqlite');BIG=3_000_000
def published():
    """The files git would take, by the rules in .gitignore. Files already added to git count even if .gitignore names them."""
    ask=lambda *a:subprocess.run(['git','-c','core.quotepath=off',*a,'ls-files','-z','--cached','--others','--exclude-standard'],cwd=R,capture_output=True,text=True,encoding='utf-8',check=True).stdout
    if (R/'.git').exists():out=ask()
    else:
        with tempfile.TemporaryDirectory() as t:subprocess.run(['git','init','-q','--bare',t],check=True);out=ask('--git-dir',t,'--work-tree',str(R))
    return [R/p for p in sorted(set(out.split('\0'))) if p and (R/p).is_file()]
def handles():
    f=R/'data'/'private'/'creator_lists'/'creators_india.csv'
    return {x['instagram_handle'].lower() for x in csv.DictReader(open(f,encoding='utf-8')) if len(x['instagram_handle'])>5} if f.exists() else set()
if __name__=='__main__':
    bad=[];F=published();H=handles()
    for f in F:
        p=f.relative_to(R).as_posix()
        if p.startswith('data/') and p!='data/README.md' or f.suffix in DATA:bad.append(f'{p}: a data file');continue
        if f.name.startswith('.env') and f.name!='.env.example':bad.append(f'{p}: holds keys');continue
        if f.stat().st_size>BIG and p!='docs/demo.mp4':bad.append(f'{p}: larger than {BIG//10**6} MB')
        if f==Path(__file__).resolve() or f.name=='package-lock.json':continue
        s=f.read_text(encoding='utf-8',errors='replace');bad+=[f'{p}: {k} ({m.group(0)[:12]}...)' for k,r in RX.items() if (m:=re.search(r,s))]
        if H and (k:=H&set(re.findall(r'[a-z0-9_][a-z0-9_.]{5,}',s.lower()))):bad.append(f'{p}: creator handle ({sorted(k)[0]})')
    print('\n'.join(bad) or f'ok: nothing private found in the {len(F)} files git would publish'+('' if H else ' (no private creator list here, so handles were not checked)'));sys.exit(bool(bad))
