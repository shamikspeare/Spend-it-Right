"""Same inputs and settings as the live app, so they can never drift apart."""
import sys,pathlib;sys.path.insert(0,str(next(p for p in pathlib.Path(__file__).resolve().parents if (p/'paths.py').exists())));import paths
from app.agents.influencer_intel.features import *
