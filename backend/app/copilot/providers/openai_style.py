"""Any service with the usual /chat/completions address (Groq, OpenRouter, a local vLLM or Ollama server)."""
import json,time,threading,requests
from .base import Provider,ModelError
class OpenAIStyle(Provider):
    def __init__(s,name,url,key,model,wait=20,extra=None,timeout=40):s.name=name;s.url=url.rstrip('/')+'/chat/completions';s.key=key;s.model=model;s.wait=wait;s.extra=extra or {};s.timeout=timeout;s.used=[];s._lock=threading.Lock()
    def ask(s,system,user,schema,name,max_tokens=1500):
        if not s.key:raise ModelError(f'no {s.name} key in .env')
        body=dict(model=s.model,messages=[dict(role='system',content=system),dict(role='user',content=user)],temperature=.2,max_completion_tokens=max_tokens,response_format=dict(type='json_schema',json_schema=dict(name=name,strict=True,schema=schema)),**s.extra);left=s.wait
        for attempt in range(3):
            try:r=requests.post(s.url,json=body,headers={'Authorization':'Bearer '+s.key},timeout=s.timeout)
            except requests.RequestException as e:raise ModelError(f'{s.name} could not be reached ({type(e).__name__})') from None
            if r.status_code in(429,500,502,503) and attempt<2:
                try:pause=float(r.headers.get('retry-after') or 2)
                except ValueError:pause=2.
                if pause<=left:left-=pause;time.sleep(pause);continue
            half=_half(r)
            if half is not None:return half
            if r.status_code!=200:raise ModelError(f'{s.name} answered {r.status_code}: {_reason(r)}')
            try:
                d=r.json();c=d['choices'][0];out=json.loads(c['message']['content'])
                if not isinstance(out,dict):raise ValueError
            except(ValueError,KeyError,IndexError,TypeError):
                if attempt<2:continue
                raise ModelError(f'{s.name} sent an answer we could not read') from None
            with s._lock:s.used=(s.used+[dict(step=name,**{k:v for k,v in (d.get('usage') or {}).items() if k in('prompt_tokens','completion_tokens','total_tokens')})])[-50:]
            return out
        raise ModelError(f'{s.name} is busy')
def _half(r):
    """Groq refuses an answer that breaks the form in one field, but sends it along. The co-pilot checks every field itself, so the rest of it is still useful."""
    if r.status_code!=400:return None
    try:d=json.loads(r.json()['error']['failed_generation']);return d if isinstance(d,dict) else None
    except(ValueError,KeyError,TypeError):return None
def _reason(r):
    try:return str(r.json()['error']['message'])[:200]
    except Exception:return 'no reason given'
