"""What the chat page may send. Anything else is refused."""
from typing import Literal
from pydantic import BaseModel,ConfigDict,Field
class Strict(BaseModel):model_config=ConfigDict(extra='forbid')
class Quote(Strict):
    """A line or sentence the manager replies to."""
    text:str=Field(max_length=600);creator:str|None=Field(None,max_length=20)
class Filters(Strict):
    """All optional. Leave a filter out to keep it as it is; send null or [] to remove it."""
    ads:list[str]|None=None;audience:list[str]|None=None;language:list[str]|None=None;sizes:list[str]|None=None;niches:list[str]|None=None;avoid:list[str]|None=None;goal:str|None=None;season:str|None=None;related:bool|None=None;max_creators:int|None=Field(None,ge=1,le=20)
class Press(Strict):
    action:Literal['approve','use_bill'];bill:Literal['best_fit','safer','fewer','with_creator']|None=None
class Message(Strict):
    text:str=Field('',max_length=2000);quote:Quote|None=None;filters:Filters|None=None;choice:int|None=Field(None,ge=0);press:Press|None=None
