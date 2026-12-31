"""The web service behind the chat page. From backend/: uvicorn app.api.server:app
Models and planner load once, at the start. Chats belong to the visitor id the page sends, so people do not see each other's."""
from contextlib import asynccontextmanager
from typing import Annotated
from fastapi import FastAPI,Header,HTTPException,Request
from fastapi.middleware.cors import CORSMiddleware
from app import config,sources
from app.text import AD,AUDIENCE,GOAL,LANGUAGE,SIZE
from app.copilot import make,brief
from .schemas import Message
@asynccontextmanager
async def start(app):
    if not hasattr(app.state,'copilot'):app.state.copilot=make()
    yield
app=FastAPI(title='Spend It Right',version='1',lifespan=start)
app.add_middleware(CORSMiddleware,allow_origins=config.WEB_ORIGINS,allow_methods=['GET','POST'],allow_headers=['Content-Type','X-Visitor'])
Visitor=Annotated[str,Header(alias='X-Visitor',max_length=64,pattern=r'^[A-Za-z0-9-]*$')]
def _chat(c,i,who):
    try:x=c.store.load(i)
    except KeyError:raise HTTPException(404,'This chat does not exist.') from None
    if x.get('owner','')!=who:raise HTTPException(404,'This chat does not exist.')
    return x
def _out(x):return {k:x[k] for k in('id','title','created','updated','messages')}|dict(approved=x['state'].get('approved'))
@app.get('/api/health')
def health(q:Request):return dict(ok=True,language_model=config.LLM_MODEL if q.app.state.copilot.model.name!='none' and config.GROQ_API_KEY else None,planned_as_of=config.PLAN_DATE)
@app.get('/api/filters')
def filters():
    """The filters below the chat box. All optional: the co-pilot works them out from the message."""
    L=lambda d,keys:[dict(value=k,label=d.get(k,k)) for k in keys]
    return dict(ads=L(AD,brief.LISTS['ads']),audience=L(AUDIENCE,brief.LISTS['audience']),language=L(LANGUAGE,brief.LISTS['language']),goal=L(GOAL,GOAL),sizes=L(SIZE,brief.SIZES),niches=L({},brief.NICHES),avoid=L({x:x.replace('_',' ') for x in brief.SUBJECTS},brief.SUBJECTS),season=L({},brief.SEASONS),notes=dict(audience='Estimated from video titles, not from YouTube\'s own age figures.',language='YouTube does not publish where viewers live, so language stands in for location.'))
@app.get('/api/sources')
def all_sources():return sources.used(sources.SOURCES)
@app.post('/api/chats',status_code=201)
def new_chat(q:Request,who:Visitor=''):return _out(q.app.state.copilot.store.new(who))
@app.get('/api/chats')
def chats(q:Request,who:Visitor=''):return q.app.state.copilot.store.all(who)
@app.get('/api/chats/{i}')
def chat(i:str,q:Request,who:Visitor=''):c=q.app.state.copilot;x=_chat(c,i,who);c.fill_in(x['messages']);return _out(x)
@app.post('/api/chats/{i}/messages')
def message(i:str,m:Message,q:Request,who:Visitor=''):
    c=q.app.state.copilot;_chat(c,i,who);f=m.filters.model_dump(exclude_unset=True) if m.filters else None
    if not(m.text.strip() or f or m.press or m.choice is not None):raise HTTPException(422,'Write a message first.')
    try:return c.say(i,m.text,m.quote and m.quote.model_dump(),f,m.choice,m.press and m.press.model_dump())
    except ValueError as e:raise HTTPException(422,str(e)) from None
