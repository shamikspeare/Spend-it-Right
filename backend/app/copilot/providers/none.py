"""No language model: the co-pilot runs on simple rules and ready sentences. Used in tests and when there is no key."""
from .base import Provider,ModelError
class Off(Provider):
    name='none'
    def ask(s,*a,**k):raise ModelError('no language model is switched on')
def make():return Off()
