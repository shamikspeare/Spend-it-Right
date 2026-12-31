"""Folders for the training, data and test scripts. The live app's own paths come from backend/app/config.py."""
import os,sys
os.environ.setdefault('HF_HUB_DISABLE_XET','1')  # plain downloads work behind more firewalls
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent/'backend'))
from app import config
_s=lambda p:str(p)+'/'
RAW=_s(config.PRIVATE/'raw');CREATOR_LISTS=_s(config.PRIVATE/'creator_lists');INTEL=_s(config.INTEL);AUDITOR=_s(config.AUDITOR);PLANNER=_s(config.PLANNER);EVAL=_s(config.PRIVATE/'evaluation');DOCS=_s(config.ROOT/'docs');PRICING=str(config.ROOT/'backend'/'app'/'pricing')
def work(name):
    """Folder for in-between files, made when first needed. Ends with a slash."""
    p=config.PRIVATE/'work'/name;p.mkdir(parents=True,exist_ok=True);return _s(p)
def near(file):return _s(Path(file).resolve().parent)
def enter(name,file):
    """The scripts read and write in-between files by plain name, so each one works inside its own work folder."""
    sys.path.insert(0,near(file));os.chdir(work(name))
def use(folder):
    """Lets a script import from another ml folder. Returns that folder."""
    d=_s(HERE/folder);sys.path.insert(0,d);return d
def with_key(p):
    """Adds the YouTube key from .env, if there is one."""
    return {**p,'key':config.YOUTUBE_API_KEY} if config.YOUTUBE_API_KEY else p
