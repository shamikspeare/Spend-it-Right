"""The co-pilot. The language model reads the manager's message and explains the plan; it never picks creators or writes a number.
understand.py message -> brief | conversation.py the turn, and when to ask | explain.py facts -> words | providers/ language models | store.py saved chats | view.py what the page gets"""
def make(planner=None,model=None,store=None):
    from app.planner import Planner
    from . import providers
    from .conversation import Copilot
    from .store import Files
    return Copilot(planner or Planner(),model or providers.load(),store or Files())
