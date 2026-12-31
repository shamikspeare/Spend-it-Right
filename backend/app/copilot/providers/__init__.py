"""One file per language model provider, each with a make(). LLM_PROVIDER in .env picks the file."""
import importlib,re
from app import config
from .base import Provider,ModelError
def load(name=None):
    n=name or config.LLM_PROVIDER
    if not re.fullmatch(r'[a-z_]+',n):raise ValueError('LLM_PROVIDER must be the name of a file in copilot/providers')
    return importlib.import_module(f'{__name__}.{n}').make()
